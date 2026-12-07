"""Ground truth is used only after retrieval scores have been computed."""
import csv
import json
from pathlib import Path

import numpy as np

from .data import evidence_ids
from .retrieval import rank

METRICS = ['hit_at_1', 'hit_at_3', 'hit_at_5', 'recall_at_5']


def score_ranking(retrieved, gold):
    gold = set(gold)
    if not gold:
        raise ValueError("Retrieval metrics require nonempty annotated evidence")
    if len(retrieved) != len(set(retrieved)):
        raise ValueError("Duplicate retrieved documents")
    return {**{f'hit_at_{k}': int(bool(set(retrieved[:k]) & gold)) for k in (1, 3, 5)},
            'recall_at_5': len(set(retrieved[:5]) & gold) / len(gold)}


def evaluate(claims, retrievers):
    selected = sorted([c for c in claims if evidence_ids(c)], key=lambda c: c['id'])
    if not selected:
        raise ValueError("No evidence-bearing evaluation claims")
    rows = []
    for name, retriever in retrievers.items():
        # Only the query string enters the retriever, never the claim object.
        scores = retriever.scores([c['claim'] for c in selected])
        for c, s in zip(selected, scores):
            indices = rank(s, retriever.ids, 5)
            ids = [int(i) for i in retriever.ids[indices]]
            rows.append({'claim_id': c['id'], 'claim': c['claim'], 'method': name,
                         'gold_doc_ids': json.dumps(evidence_ids(c)),
                         'retrieved_doc_ids': json.dumps(ids),
                         'retrieved_scores': json.dumps([float(v) for v in s[indices]]),
                         **score_ranking(ids, evidence_ids(c))})
    metrics = [{'method': name, 'n_claims': len(selected),
                **{m: float(np.mean([r[m] for r in rows if r['method'] == name])) for m in METRICS}}
               for name in retrievers]
    return rows, metrics


def write_csv(path, rows):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with Path(path).open('w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def paired_bootstrap(rows, claims, samples=10000, seed=495):
    """Resample connected gold-document groups to keep related claims together.

    Claims sharing any evidence paper are joined transitively into clusters. Both
    methods use the same sampled clusters, preserving their paired comparison.
    """
    a = {r['claim_id']: r for r in rows if r['method'] == 'keyword'}
    b = {r['claim_id']: r for r in rows if r['method'] == 'semantic'}
    ids = sorted(a)
    assert a.keys() == b.keys()
    parent = {i: i for i in ids}

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    owner = {}
    for c in claims:
        if c['id'] not in parent:
            continue
        for d in evidence_ids(c):
            if d in owner:
                parent[root(c['id'])] = root(owner[d])
            owner[d] = c['id']
    groups = {}
    for i in ids:
        groups.setdefault(root(i), []).append(i)
    clusters = list(groups.values())
    counts = np.array([len(g) for g in clusters])
    rng = np.random.default_rng(seed)
    draws = rng.integers(len(clusters), size=(samples, len(clusters)))
    result = {'method': 'paired percentile bootstrap of connected evidence-document clusters',
              'samples': samples, 'seed': seed, 'n_clusters': len(clusters),
              'largest_cluster': int(counts.max()), 'confidence_level': 0.95,
              'difference_direction': 'semantic minus keyword', 'metrics': {}}
    for m in METRICS:
        sums = np.array([sum(b[i][m] - a[i][m] for i in g) for g in clusters])
        differences = sums[draws].sum(axis=1) / counts[draws].sum(axis=1)
        lo, hi = np.percentile(differences, [2.5, 97.5])
        result['metrics'][m] = {'difference': float(sums.sum() / counts.sum()),
                                'lower': float(lo), 'upper': float(hi)}
    return result
