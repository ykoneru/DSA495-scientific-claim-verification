"""Read and validate SciFact without changing source IDs or sentence boundaries."""
import hashlib
import json
from pathlib import Path

import numpy as np


def read_jsonl(path):
    with Path(path).open(encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write_json(path, value):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def load_corpus(path="data/corpus.jsonl"):
    docs = read_jsonl(path)
    ids = [d["doc_id"] for d in docs]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate document IDs")
    for d in docs:
        if not isinstance(d["doc_id"], int) or not isinstance(d["title"], str) or not d["title"].strip():
            raise ValueError("Invalid ID or empty title")
        if not isinstance(d["abstract"], list) or not d["abstract"]:
            raise ValueError("Empty or invalid abstract")
        if any(not isinstance(s, str) or not s.strip() for s in d["abstract"]):
            raise ValueError("Empty or invalid abstract sentence")
    return sorted(docs, key=lambda d: d["doc_id"])


def evidence_ids(claim):
    return sorted(int(k) for k, rationales in claim.get("evidence", {}).items() if rationales)


def validate_claims(claims, docs, labeled=True):
    by_id = {d["doc_id"]: d for d in docs}
    ids = [c["id"] for c in claims]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate claim IDs")
    for c in claims:
        if not isinstance(c["id"], int) or not isinstance(c["claim"], str) or not c["claim"].strip():
            raise ValueError("Invalid claim")
        if labeled and not isinstance(c.get("evidence"), dict):
            raise ValueError("Missing evidence mapping")
        for doc_id, rationales in c.get("evidence", {}).items():
            if int(doc_id) not in by_id:
                raise ValueError("Evidence ID outside corpus")
            for r in rationales:
                if r["label"] not in {"SUPPORT", "CONTRADICT"} or not r["sentences"]:
                    raise ValueError("Invalid evidence annotation")
                if any(not isinstance(i, int) or not 0 <= i < len(by_id[int(doc_id)]["abstract"])
                       for i in r["sentences"]):
                    raise ValueError("Invalid evidence sentence index")
        if any(i not in by_id for i in c.get("cited_doc_ids", [])):
            raise ValueError("Cited ID outside corpus")


def describe(values):
    a = np.asarray(values)
    return {"min": int(a.min()), "median": float(np.median(a)), "mean": float(a.mean()),
            "p95": float(np.percentile(a, 95)), "max": int(a.max())}


def dataset_summary(docs, splits):
    for name, claims in splits.items():
        validate_claims(claims, docs, labeled=name != "test")
    idsets = [set(c["id"] for c in cs) for cs in splits.values()]
    if any(a & b for i, a in enumerate(idsets) for b in idsets[i+1:]):
        raise ValueError("Claim IDs overlap between splits")
    counts = {}
    for name, cs in splits.items():
        counts[name] = {"claims": len(cs), "unique_claim_texts": len({c['claim'] for c in cs})}
        if name != "test":
            sizes = [len(evidence_ids(c)) for c in cs]
            counts[name].update(evidence_bearing=sum(n > 0 for n in sizes),
                                excluded_no_evidence=sum(n == 0 for n in sizes),
                                multiple_evidence_documents=sum(n > 1 for n in sizes),
                                evidence_document_links=sum(sizes))
    return {"corpus_size": len(docs), "splits": counts,
            "total_claims": sum(len(cs) for cs in splits.values()),
            "abstract_words": describe([len(' '.join(d['abstract']).split()) for d in docs]),
            "title_and_abstract_words": describe([len(document_text(d).split()) for d in docs]),
            "abstract_sentences": describe([len(d['abstract']) for d in docs]),
            "duplicate_document_ids": 0, "empty_titles": 0, "empty_abstracts": 0,
            "duplicate_document_texts": len(docs) - len({document_text(d) for d in docs}),
            "exact_train_dev_text_overlap": len({c['claim'] for c in splits['train']} &
                                                 {c['claim'] for c in splits['dev']}),
            "source": "https://github.com/allenai/scifact",
            "claims_license": "CC BY 4.0", "abstracts_license": "ODC-By 1.0",
            "file_sha256": {p.name: sha256(p) for p in sorted(Path('data').glob('*.jsonl'))}}


def document_text(doc):
    return " ".join([doc["title"]] + doc["abstract"])
