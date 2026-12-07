"""Build figures and examples from saved final results, without changing retrieval."""
import csv
import json
import os
from pathlib import Path

os.environ.setdefault('MPLCONFIGDIR', '.cache/matplotlib')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

from .data import evidence_ids, write_json
from .evaluation import METRICS, write_csv
from .retrieval import search

DEMO_CLAIMS = [
    'Vitamin D supplementation reduces the risk of respiratory infections.',
    'Getting enough sleep improves concentration and focus throughout the day.',
    'Regular physical activity improves cardiovascular health.',
]


def read_csv(path):
    with Path(path).open(newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))


def figure(metrics):
    labels = ['Hit@1', 'Hit@3', 'Hit@5']
    plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 14, 'svg.fonttype': 'none'})
    fig, ax = plt.subplots(figsize=(10, 6))
    x = np.arange(3)
    plot_rows = []
    for j, (method, name, color) in enumerate([
            ('keyword', 'Keyword (word counts)', '#457B9D'),
            ('semantic', 'Semantic (MiniLM)', '#E07A3F')]):
        row = next(r for r in metrics if r['method'] == method)
        values = [float(row[m]) * 100 for m in METRICS[:3]]
        bars = ax.bar(x + (j - .5) * .36, values, .36, color=color, label=name)
        ax.bar_label(bars, labels=[f'{v:.1f}%' for v in values], padding=5, fontsize=13)
        plot_rows.extend({'method': method, 'metric': label, 'percent': v}
                         for label, v in zip(labels, values))
    ax.set_xticks(x, labels)
    ax.set_ylim(0, 100)
    ax.set_ylabel('Claims with annotated evidence retrieved (%)')
    ax.set_title('Finding evidence papers in SciFact', loc='left', fontsize=20, weight='bold', pad=30)
    ax.text(0, 1.025, f"Held-out evaluation: {metrics[0]['n_claims']} evidence-bearing claims | 5,183 abstracts",
            transform=ax.transAxes, fontsize=12, color='#444444')
    ax.yaxis.grid(True, alpha=.18)
    ax.set_axisbelow(True)
    ax.spines[['top', 'right']].set_visible(False)
    ax.legend(loc='upper left', frameon=False, fontsize=12)
    fig.text(.13, .025, 'Hit@k: at least one annotated evidence paper among the first k results.\n'
             'Retrieval relevance does not establish whether a claim is true.', fontsize=11, color='#444444')
    fig.subplots_adjust(left=.13, right=.98, bottom=.19, top=.82)
    fig.savefig('results/retrieval_comparison.png', dpi=300)
    fig.savefig('results/retrieval_comparison.svg')
    plt.close(fig)
    write_csv('results/figure_values.csv', plot_rows)


def format_results(results):
    lines = []
    for r in results:
        lines.append(f"{r['rank']}. **{r['title']}** — document `{r['doc_id']}`, cosine {r['score']:.6f}.")
        for s in r['relevance_sentences_not_verified_evidence']:
            lines.append(f"   - Query-similar sentence {s['sentence_index']} (zero-based; cosine {s['cosine']:.4f}): {s['text']}")
        if r.get('existing_human_annotations'):
            lines.append('   - Existing SciFact human annotations (NOT model predictions): ' +
                         json.dumps(r['existing_human_annotations'], ensure_ascii=False))
    return '\n'.join(lines)


def generate_reports(docs, splits, retrievers, summary):
    metrics = read_csv('results/metrics.csv')
    rows = read_csv('results/per_claim_results.csv')
    semantic = retrievers['semantic']
    by_doc = {d['doc_id']: d for d in docs}
    by_claim = {c['id']: c for c in splits['dev']}
    paired = {}
    for row in rows:
        paired.setdefault(int(row['claim_id']), {})[row['method']] = row
    categories = {'both_succeed': [], 'semantic_only': [], 'keyword_only': [], 'both_fail': []}
    for claim_id, pair in sorted(paired.items()):
        a, b = int(pair['keyword']['hit_at_5']), int(pair['semantic']['hit_at_5'])
        key = {(1, 1): 'both_succeed', (0, 1): 'semantic_only',
               (1, 0): 'keyword_only', (0, 0): 'both_fail'}[(a, b)]
        categories[key].append(claim_id)
    write_json('results/error_categories.json', {k: {'count': len(v), 'claim_ids': v} for k, v in categories.items()})
    analysis = ['# Held-out error analysis',
        'Success means at least one annotated evidence document occurs in the top five. '
        'Examples use the smallest claim ID in each nonempty category, a reproducible selection rule. '
        'These examples are illustrative, not a random sample or a new performance estimate. '
        'Non-annotated retrievals may still be relevant.',
        'All quoted sentences below are copied from SciFact abstracts. Source: Wadden et al. (2020), '
        'https://github.com/allenai/scifact. Abstracts: ODC-By 1.0; claims/annotations: CC BY 4.0.']
    examples = {}
    notes_path = Path('results/interpretation_notes.json')
    notes = json.loads(notes_path.read_text()) if notes_path.exists() else {}
    for key, ids in categories.items():
        analysis.append(f'\n## {key.replace("_", " ").title()} ({len(ids)} claims)')
        if not ids:
            analysis.append('No examples occurred in this category.')
            continue
        c = by_claim[ids[0]]
        entry = {'claim_id': c['id'], 'claim': c['claim'], 'gold_doc_ids': evidence_ids(c), 'retrievals': {}}
        analysis.extend([f"Claim {c['id']}: **{c['claim']}**", f"Annotated evidence IDs: {evidence_ids(c)}."])
        for doc_id in evidence_ids(c):
            d = by_doc[doc_id]
            analysis.append(f"Gold paper `{doc_id}`: **{d['title']}**")
            for r in c['evidence'][str(doc_id)]:
                analysis.append(f"Existing human annotation: {r['label']}; not predicted by this system.")
                for i in r['sentences']:
                    analysis.append(f"- Human-selected evidence sentence {i}: {d['abstract'][i]}")
        for method in ['keyword', 'semantic']:
            saved = paired[c['id']][method]
            retrieved = []
            for pos, (did, score) in enumerate(zip(json.loads(saved['retrieved_doc_ids']),
                                                  json.loads(saved['retrieved_scores'])), 1):
                d = by_doc[did]
                retrieved.append({'rank': pos, 'doc_id': did, 'title': d['title'], 'score': score,
                    'relevance_sentences_not_verified_evidence': semantic.relevant_sentences(c['claim'], d)})
            entry['retrievals'][method] = retrieved
            analysis.extend([f'\n### {method.title()} top five', format_results(retrieved)])
            found = set(json.loads(saved['retrieved_doc_ids'])) & set(evidence_ids(c))
            analysis.append(f'Observed: annotated documents found in the top five: {sorted(found)}.')
        analysis.append('Possible explanation (interpretation, not a causal test): ' + notes.get(key,
            'Inspect wording and scientific concepts in the results above. Word overlap and semantic similarity '
            'are different ranking signals; matching a topic alone does not establish evidential relevance.'))
        examples[key] = entry
    Path('results/error_analysis.md').write_text('\n\n'.join(analysis) + '\n')
    write_json('results/error_examples.json', examples)
    demos, demo_text = [], ['# Original-claim demonstrations',
        'Qualitative outputs, not an evaluation of truth or evidence correctness. Scores are cosine similarities, '
        'not probabilities. Sentence selection is semantic relevance, not human-verified evidence. '
        'Exact matches are checked against all official train/dev/test query strings; this does not establish that '
        'the concepts are novel. Corpus and quotation attribution: https://github.com/allenai/scifact.']
    all_claims = [c for cs in splits.values() for c in cs]
    for claim in DEMO_CLAIMS:
        exact = [c['id'] for c in all_claims if c['claim'] == claim]
        normalized = [c['id'] for c in all_claims if c['claim'].strip().casefold() == claim.strip().casefold()]
        entry = {'claim': claim, 'exact_matches': exact, 'casefold_matches': normalized, 'methods': {}}
        demo_text.extend([f'\n## {claim}', f'Exact dataset matches: {exact}. Case-insensitive matches: {normalized}.'])
        for method in ['keyword', 'semantic']:
            output = search(claim, method, retrievers[method], semantic, docs, all_claims)
            entry['methods'][method] = output
            demo_text.extend([f'### {method.title()}', format_results(output)])
        demos.append(entry)
    write_json('results/example_outputs.json', demos)
    Path('results/example_output.md').write_text('\n\n'.join(demo_text) + '\n')
    figure(metrics)
    print('Reports, demonstrations, and PNG/SVG figures generated from saved final results.')

