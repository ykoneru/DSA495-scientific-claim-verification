"""Run from the project root. Use --help for setup, development, and final evaluation."""
import argparse
import json
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path

from scisearch.data import load_corpus, read_jsonl, dataset_summary, sha256, write_json
from scisearch.evaluation import evaluate, write_csv, paired_bootstrap
from scisearch.retrieval import CONFIG, KeywordRetriever, SemanticRetriever, search


def fingerprints():
    paths = [Path('run_project.py')] + sorted(Path('scisearch').glob('*.py'))
    return {str(p): sha256(p) for p in paths}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['develop', 'freeze', 'evaluate', 'search', 'report'])
    parser.add_argument('--claim', help='Any scientific claim; no generated truth labels')
    parser.add_argument('--method', choices=['keyword', 'semantic'], default='semantic')
    args = parser.parse_args()
    docs = load_corpus()
    splits = {n: read_jsonl(f'data/claims_{n}.jsonl') for n in ['train', 'dev', 'test']}
    summary = dataset_summary(docs, splits)
    freeze_path = Path('results/method_freeze.json')
    if args.command == 'freeze':
        if not Path('results/development_metrics.csv').exists():
            parser.error('Run develop before freezing the final experiment.')
        if freeze_path.exists():
            parser.error('An experiment is already frozen; preserve it rather than overwrite it.')
        write_json(freeze_path, {'frozen_at': datetime.now(timezone.utc).isoformat(),
                    'config': CONFIG, 'source_sha256': fingerprints(),
                    'data_sha256': summary['file_sha256'],
                    'model': json.loads(Path('models/provenance.json').read_text()),
                    'python': sys.version, 'platform': platform.platform(),
                    'note': 'Reproduction of the November 28, 2026 experiment after reporting cleanup. Results were already known; retrieval methods were not tuned.'})
        print('Methods frozen. Now run evaluate.')
        return
    if args.command == 'evaluate':
        if not freeze_path.exists():
            parser.error('Run develop and freeze before final evaluation.')
        frozen = json.loads(freeze_path.read_text())
        if frozen['source_sha256'] != fingerprints() or frozen['config'] != CONFIG:
            parser.error('Source/config changed since freeze. Preserve the experiment and investigate.')
        if frozen['data_sha256'] != summary['file_sha256']:
            parser.error('Dataset changed since freeze.')
        if frozen['model'] != json.loads(Path('models/provenance.json').read_text()):
            parser.error('Model revision changed since freeze.')
        if Path('results/metrics.csv').exists():
            parser.error('Final results already exist; use report to regenerate presentation artifacts. See README for reproducing into a fresh results folder.')
    semantic = SemanticRetriever(docs)
    keyword = KeywordRetriever(docs)
    retrievers = {'keyword': keyword, 'semantic': semantic}
    summary['semantic_representation'] = semantic.stats
    summary['keyword_vocabulary_size'] = len(keyword.vectorizer.vocabulary_)
    write_json('results/dataset_summary.json', summary)
    if args.command == 'search':
        if not args.claim:
            parser.error('search requires --claim')
        result = search(args.claim, args.method, retrievers[args.method], semantic, docs,
                        splits['train'] + splits['dev'])
        print(json.dumps({'claim': args.claim, 'notice': 'Similarity is not truth probability. Selected sentences indicate relevance only.',
                          'results': result}, indent=2, ensure_ascii=False))
    elif args.command == 'develop':
        if freeze_path.exists():
            parser.error('Development is closed after freeze.')
        # Two exact query strings overlap across official splits. Exclude them from
        # development to avoid inspecting a final query during development.
        dev_texts = {c['claim'] for c in splits['dev']}
        training = [c for c in splits['train'] if c['claim'] not in dev_texts]
        rows, metrics = evaluate(training, retrievers)
        write_csv('results/development_per_claim.csv', rows)
        write_csv('results/development_metrics.csv', metrics)
        print(json.dumps(metrics, indent=2))
    elif args.command == 'evaluate':
        rows, metrics = evaluate(splits['dev'], retrievers)
        write_csv('results/per_claim_results.csv', rows)
        write_csv('results/metrics.csv', metrics)
        write_json('results/uncertainty.json', paired_bootstrap(rows, splits['dev']))
        write_json('results/evaluation_run.json', {'completed_at': datetime.now(timezone.utc).isoformat(),
            'freeze_sha256': sha256(freeze_path), 'source_sha256': fingerprints(),
            'metrics_sha256': sha256('results/metrics.csv'),
            'per_claim_sha256': sha256('results/per_claim_results.csv')})
        print(json.dumps(metrics, indent=2))
    elif args.command == 'report':
        from scisearch.reporting import generate_reports
        generate_reports(docs, splits, retrievers, summary)


if __name__ == '__main__':
    main()
