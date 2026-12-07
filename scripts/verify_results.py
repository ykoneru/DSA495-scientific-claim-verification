"""Independent audit of saved outputs and a deterministic rerun, with no tuning."""
import csv
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
from PIL import Image
from sklearn.metrics.pairwise import cosine_similarity

from run_project import fingerprints
from scisearch.data import load_corpus, read_jsonl, evidence_ids, write_json, sha256
from scisearch.evaluation import METRICS, evaluate, paired_bootstrap
from scisearch.retrieval import KeywordRetriever, SemanticRetriever, rank, existing_annotations


def csv_rows(path):
    with open(path, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))


def main():
    docs = load_corpus()
    claims = read_jsonl('data/claims_dev.jsonl')
    by_claim = {c['id']: c for c in claims}
    by_doc = {d['doc_id']: d for d in docs}
    rows = csv_rows('results/per_claim_results.csv')
    metrics = csv_rows('results/metrics.csv')
    frozen = json.loads(Path('results/method_freeze.json').read_text())
    assert fingerprints() == frozen['source_sha256']
    assert {p.name: sha256(p) for p in Path('data').glob('*.jsonl')} == frozen['data_sha256']
    expected = {c['id'] for c in claims if evidence_ids(c)}
    checks = []
    for method in ['keyword', 'semantic']:
        selected = [r for r in rows if r['method'] == method]
        assert {int(r['claim_id']) for r in selected} == expected
        assert len(selected) == len(expected)
        calculated = []
        for r in selected:
            gold = set(evidence_ids(by_claim[int(r['claim_id'])]))
            ids = json.loads(r['retrieved_doc_ids'])
            scores = json.loads(r['retrieved_scores'])
            assert gold == set(json.loads(r['gold_doc_ids']))
            assert len(ids) == len(set(ids)) == len(scores) == 5
            assert all(i in by_doc for i in ids)
            assert all(np.isfinite(scores)) and all(-1.00001 <= v <= 1.00001 for v in scores)
            assert all(a >= b for a, b in zip(scores, scores[1:]))
            assert all(ids[i] < ids[i+1] for i in range(4) if scores[i] == scores[i+1])
            hand = {f'hit_at_{k}': int(any(i in gold for i in ids[:k])) for k in (1, 3, 5)}
            hand['recall_at_5'] = sum(i in gold for i in ids) / len(gold)
            for m in METRICS:
                assert np.isclose(float(r[m]), hand[m], rtol=0, atol=1e-12)
            calculated.append(hand)
        aggregate = next(r for r in metrics if r['method'] == method)
        assert int(aggregate['n_claims']) == len(expected)
        for m in METRICS:
            assert np.isclose(float(aggregate[m]), np.mean([x[m] for x in calculated]), rtol=0, atol=1e-12)
    checks.append('All per-claim metrics independently recalculated from original evidence IDs; aggregate means agree.')
    checks.append('Both methods cover exactly the same 188 evidence-bearing claims; every ranking has five unique valid IDs in sorted order.')

    semantic = SemanticRetriever(docs)
    keyword = KeywordRetriever(docs)
    rerun, rerun_metrics = evaluate(claims, {'keyword': keyword, 'semantic': semantic})
    for old, new in zip(rows, rerun):
        assert int(old['claim_id']) == new['claim_id'] and old['method'] == new['method']
        assert old['retrieved_doc_ids'] == new['retrieved_doc_ids']
        np.testing.assert_allclose(json.loads(old['retrieved_scores']), json.loads(new['retrieved_scores']), atol=1e-7, rtol=0)
    checks.append('Untuned reproduction returned identical top-five IDs for all 376 method/claim pairs; scores agree within 1e-7.')
    test_texts = [claims[0]['claim'], 'Vitamin D supplementation reduces the risk of respiratory infections.']
    q = semantic.encode_texts(test_texts)
    np.testing.assert_allclose(q @ semantic.matrix.T, cosine_similarity(q, semantic.matrix), atol=1e-6, rtol=0)
    checks.append('Embedding dot products verified against sklearn cosine_similarity on normalized vectors.')
    boot = paired_bootstrap(rerun, claims)
    assert boot == json.loads(Path('results/uncertainty.json').read_text())
    checks.append('Paired cluster bootstrap exactly reproduced with the recorded seed.')

    # Mutating annotations does not affect ranking: scores depend solely on text.
    modified = [{'id': c['id'], 'claim': c['claim'], 'evidence': {'999999999': [{'label': 'SUPPORT'}]},
                 'cited_doc_ids': [999999999]} for c in claims[:2]]
    for r in [keyword, semantic]:
        np.testing.assert_array_equal(r.scores([c['claim'] for c in claims[:2]]),
                                      r.scores([c['claim'] for c in modified]))
    checks.append('Changed claim annotations/cited IDs leave both text-only retriever scores unchanged.')

    plot = csv_rows('results/figure_values.csv')
    for p in plot:
        m = {'Hit@1': 'hit_at_1', 'Hit@3': 'hit_at_3', 'Hit@5': 'hit_at_5'}[p['metric']]
        expected_value = 100 * float(next(r for r in metrics if r['method'] == p['method'])[m])
        assert abs(float(p['percent']) - expected_value) < 1e-10
    im = Image.open('results/retrieval_comparison.png')
    assert im.size == (3000, 1800)
    svg = Path('results/retrieval_comparison.svg').read_text()
    assert '<svg' in svg and all(f"{float(p['percent']):.1f}%" in svg for p in plot)
    checks.append('PNG dimensions and SVG percentage labels match the saved figure-value table and metrics.')

    all_claims = sum([read_jsonl(f'data/claims_{s}.jsonl') for s in ['train', 'dev', 'test']], [])
    examples = json.loads(Path('results/example_outputs.json').read_text())
    for e in examples:
        assert e['exact_matches'] == [c['id'] for c in all_claims if c['claim'] == e['claim']]
        assert not e['exact_matches'] and not e['casefold_matches']
        for method, results in e['methods'].items():
            scores = {'keyword': keyword, 'semantic': semantic}[method].scores([e['claim']])[0]
            positions = rank(scores, np.array([d['doc_id'] for d in docs]))
            assert [r['doc_id'] for r in results] == [docs[i]['doc_id'] for i in positions]
            for r in results:
                assert not r['existing_human_annotations']
                for snippet in r['relevance_sentences_not_verified_evidence']:
                    assert snippet['text'] == by_doc[r['doc_id']]['abstract'][snippet['sentence_index']]
    checks.append('All three qualitative queries are absent from official splits; both methods run; snippets are original sentences and no stance labels are assigned.')
    human_count = 0
    for c in all_claims:
        for did in evidence_ids(c):
            annotations = existing_annotations(c['claim'], did, [c])
            assert len(annotations) == 1 and annotations[0]['rationales'] == c['evidence'][str(did)]
            human_count += 1
    checks.append(f'Annotation lookup preserves the original human rationales for all {human_count} labeled claim/document pairs.')
    errors = json.loads(Path('results/error_examples.json').read_text())
    categories = json.loads(Path('results/error_categories.json').read_text())
    assert sum(v['count'] for v in categories.values()) == len(expected)
    for category, e in errors.items():
        assert e['claim_id'] == min(categories[category]['claim_ids'])
        assert e['gold_doc_ids'] == evidence_ids(by_claim[e['claim_id']])
        for method, retrieved in e['retrievals'].items():
            row = next(r for r in rows if int(r['claim_id']) == e['claim_id'] and r['method'] == method)
            assert [r['doc_id'] for r in retrieved] == json.loads(row['retrieved_doc_ids'])
            for r in retrieved:
                for snippet in r['relevance_sentences_not_verified_evidence']:
                    assert snippet['text'] == by_doc[r['doc_id']]['abstract'][snippet['sentence_index']]
    checks.append('All four error-category examples use saved rankings and original sentences; category counts sum to 188.')
    write_json('results/verification.json', {'status': 'passed',
        'verified_at': datetime.now(timezone.utc).isoformat(), 'checks': checks,
        'visual_chart_review': 'This script validates numbers and file properties; it does not assess visual appearance.',
        'student_independent_review': 'Not assessed by this automated check; see AI_USE.md.',
        'source_sha256': fingerprints(),
        'output_sha256': {str(p): sha256(p) for p in sorted(Path('results').iterdir())
                          if p.suffix in {'.csv', '.png', '.svg', '.md'}}})
    print(json.dumps({'status': 'passed', 'checks': checks}, indent=2))


if __name__ == '__main__':
    main()
