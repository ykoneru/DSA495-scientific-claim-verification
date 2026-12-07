"""Retrievers accept document text and query text only, never claim annotations."""
import hashlib
import json
import os
from pathlib import Path

os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")

import numpy as np
import torch
from sentence_transformers import SentenceTransformer
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.preprocessing import normalize

from .data import describe, document_text, write_json

CONFIG = {
    "keyword": "raw word counts; lowercase; Unicode word tokens of length >=1; no stopwords or stemming; L2 cosine",
    "token_pattern": r"(?u)\b\w+\b",
    "model_id": "sentence-transformers/all-MiniLM-L6-v2",
    "semantic": "title + abstract; sentence-packed chunks; mean of L2-normalized chunks then L2 normalization",
    "max_sequence_length": 256,
    "tie_break": "ascending numeric document ID",
    "device": "cpu",
    "batch_size": 32,
}


def rank(scores, ids, k=5):
    scores, ids = np.asarray(scores), np.asarray(ids)
    if scores.shape != ids.shape or not np.isfinite(scores).all() or k < 1:
        raise ValueError("Invalid scores, IDs, or k")
    return np.lexsort((ids, -scores))[:k]


def pack_chunks(units, tokenizer, limit=256):
    """Greedy sentence packing. Long units split on words, then characters if needed.

    Every non-whitespace character is retained in order. Token counts include special
    tokens, so no chunk is silently truncated. The rule uses no query or gold labels.
    """
    def fits(text):
        return len(tokenizer.encode(text, add_special_tokens=True, truncation=False)) <= limit

    pieces = []
    for unit in units:
        unit = " ".join(unit.split())
        if not unit:
            continue
        if fits(unit):
            pieces.append(unit)
            continue
        current = ""
        for word in unit.split():
            candidate = (current + " " + word).strip()
            if fits(candidate):
                current = candidate
            else:
                if current:
                    pieces.append(current)
                current = word
                # Rare pathological single word: preserve it through character slices.
                while not fits(current):
                    lo, hi = 1, len(current)
                    while lo < hi:
                        mid = (lo + hi + 1) // 2
                        if fits(current[:mid]):
                            lo = mid
                        else:
                            hi = mid - 1
                    pieces.append(current[:lo])
                    current = current[lo:]
        if current:
            pieces.append(current)
    chunks, current = [], ""
    for piece in pieces:
        candidate = (current + " " + piece).strip()
        if fits(candidate):
            current = candidate
        else:
            chunks.append(current)
            current = piece
    if current:
        chunks.append(current)
    if not chunks:
        raise ValueError("Query/document contains no text")
    assert all(fits(c) for c in chunks)
    assert ''.join(''.join(units).split()) == ''.join(''.join(chunks).split())
    return chunks


class KeywordRetriever:
    def __init__(self, docs):
        self.ids = np.array([d["doc_id"] for d in docs])
        self.vectorizer = CountVectorizer(lowercase=True, token_pattern=CONFIG["token_pattern"])
        self.matrix = normalize(self.vectorizer.fit_transform([document_text(d) for d in docs]))

    def scores(self, queries):
        q = normalize(self.vectorizer.transform(queries))
        return (q @ self.matrix.T).toarray()


class SemanticRetriever:
    def __init__(self, docs, cache_dir=".cache/embeddings", model_path="models/all-MiniLM-L6-v2"):
        torch.manual_seed(0)
        torch.set_num_threads(4)
        torch.use_deterministic_algorithms(True)
        self.ids = np.array([d["doc_id"] for d in docs])
        self.model = SentenceTransformer(model_path, device="cpu", local_files_only=True,
                                         trust_remote_code=False)
        self.model.max_seq_length = CONFIG["max_sequence_length"]
        self.model.eval()
        self.tokenizer = self.model.tokenizer
        provenance = json.loads(Path("models/provenance.json").read_text())
        key_material = json.dumps({"config": CONFIG, "model": provenance,
            "documents": [(d['doc_id'], document_text(d)) for d in docs]}, sort_keys=True)
        self.cache_key = hashlib.sha256(key_material.encode()).hexdigest()
        cache = Path(cache_dir) / self.cache_key
        cache.mkdir(parents=True, exist_ok=True)
        if (cache / "vectors.npz").exists():
            stored = np.load(cache / "vectors.npz", allow_pickle=False)
            if not np.array_equal(stored['ids'], self.ids):
                raise ValueError("Cached document IDs do not match corpus")
            self.matrix = stored['vectors']
            self.stats = json.loads((cache / "stats.json").read_text())
        else:
            chunks, offsets, lengths, chunk_counts = [], [0], [], []
            for d in docs:
                units = [d['title']] + d['abstract']
                lengths.append(len(self.tokenizer.encode(document_text(d), truncation=False)))
                parts = pack_chunks(units, self.tokenizer, self.model.max_seq_length)
                chunks.extend(parts)
                offsets.append(len(chunks))
                chunk_counts.append(len(parts))
            print(f"Encoding {len(chunks)} chunks for {len(docs)} documents...", flush=True)
            vectors = self.model.encode(chunks, batch_size=32, normalize_embeddings=True,
                                        show_progress_bar=True, convert_to_numpy=True)
            self.matrix = normalize(np.stack([vectors[a:b].mean(axis=0)
                                              for a, b in zip(offsets[:-1], offsets[1:])]))
            self.stats = {"embedding_dimensions": int(self.matrix.shape[1]),
                "max_sequence_length": self.model.max_seq_length,
                "title_and_abstract_tokens_with_specials": describe(lengths),
                "documents_exceeding_limit_without_chunking": sum(n > self.model.max_seq_length for n in lengths),
                "total_chunks": len(chunks), "chunks_per_document": describe(chunk_counts),
                "maximum_actual_chunk_tokens": max(len(self.tokenizer.encode(c)) for c in chunks),
                "truncated_chunks": 0, "cache_key": self.cache_key,
                "model_revision": provenance['revision']}
            np.savez_compressed(cache / "vectors.npz", ids=self.ids, vectors=self.matrix)
            write_json(cache / "stats.json", self.stats)
        if self.matrix.shape != (len(docs), 384) or not np.isfinite(self.matrix).all():
            raise ValueError("Invalid cached embeddings")
        if not np.allclose(np.linalg.norm(self.matrix, axis=1), 1, atol=1e-5):
            raise ValueError("Document vectors must have unit length")

    def encode_texts(self, texts):
        chunks, offsets = [], [0]
        for text in texts:
            chunks.extend(pack_chunks([text], self.tokenizer, self.model.max_seq_length))
            offsets.append(len(chunks))
        vectors = self.model.encode(chunks, batch_size=32, normalize_embeddings=True,
                                    show_progress_bar=False, convert_to_numpy=True)
        return normalize(np.stack([vectors[a:b].mean(axis=0) for a, b in zip(offsets[:-1], offsets[1:])]))

    def scores(self, queries):
        return self.encode_texts(queries) @ self.matrix.T

    def relevant_sentences(self, query, doc, n=2):
        vectors = self.encode_texts([query] + doc['abstract'])
        scores = vectors[1:] @ vectors[0]
        indices = rank(scores, np.arange(len(scores)), n)
        return [{"sentence_index": int(i), "text": doc['abstract'][i],
                 "cosine": float(scores[i])} for i in indices]


def existing_annotations(query, doc_id, claims):
    """Attach only exact-string matches after ranking. Never infer a label."""
    return [{"claim_id": c['id'], "source": "SciFact existing human annotation, not a prediction",
             "rationales": c['evidence'][str(doc_id)]}
            for c in claims if c['claim'] == query and str(doc_id) in c.get('evidence', {})]


def search(query, method, retriever, semantic, docs, claims=(), k=5):
    if not query.strip():
        raise ValueError("Please enter a non-empty scientific claim")
    scores = retriever.scores([query])[0]
    results = []
    for pos, idx in enumerate(rank(scores, retriever.ids, k), 1):
        d = docs[idx]
        results.append({"rank": pos, "doc_id": d['doc_id'], "title": d['title'],
                        "score": float(scores[idx]), "method": method,
                        "relevance_sentences_not_verified_evidence": semantic.relevant_sentences(query, d),
                        "existing_human_annotations": existing_annotations(query, d['doc_id'], claims)})
    return results
