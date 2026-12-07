"""Small synthetic unit cases are tests, not experimental observations."""
import numpy as np
import pytest
from sklearn.metrics.pairwise import cosine_similarity
from transformers import AutoTokenizer

from scisearch.data import evidence_ids, load_corpus
from scisearch.evaluation import score_ranking, evaluate, paired_bootstrap
from scisearch.retrieval import KeywordRetriever, rank, pack_chunks, existing_annotations


def test_metrics_hand_calculated():
    assert score_ranking([1, 2, 3, 4, 5], [2, 6]) == {
        'hit_at_1': 0, 'hit_at_3': 1, 'hit_at_5': 1, 'recall_at_5': .5}
    assert score_ranking([1, 2, 3, 4, 5], [1, 3])['recall_at_5'] == 1
    assert score_ranking([1, 2, 3, 4, 5], [6])['hit_at_5'] == 0
    with pytest.raises(ValueError):
        score_ranking([1], [])
    with pytest.raises(ValueError):
        score_ranking([1, 1], [1])


def test_tie_break_and_scores():
    assert rank([.3, .9, .9, .1], [4, 7, 2, 1]).tolist() == [2, 1, 0, 3]
    assert rank([0, 0, 0], [9, 1, 3], 2).tolist() == [1, 2]
    with pytest.raises(ValueError):
        rank([np.nan], [1])


def test_cosine_hand_calculated():
    docs = [{'doc_id': 1, 'title': 'cat cat', 'abstract': ['dog']},
            {'doc_id': 2, 'title': 'dog', 'abstract': ['dog']}]
    r = KeywordRetriever(docs)
    np.testing.assert_allclose(r.scores(['cat'])[0], [2 / np.sqrt(5), 0])
    q = r.vectorizer.transform(['cat dog'])
    np.testing.assert_allclose(r.scores(['cat dog']), cosine_similarity(q, r.matrix))
    assert np.all(r.scores(['unknownvocabulary']) == 0)


def test_chunk_coverage_and_limit():
    t = AutoTokenizer.from_pretrained('models/all-MiniLM-L6-v2', local_files_only=True)
    for units in [['Short title.', 'One sentence.', 'Another sentence.'],
                  [' '.join(['immunohistochemistry'] * 500), 'Last important conclusion.'],
                  ['a b c ' * 1000]]:
        chunks = pack_chunks(units, t)
        assert ''.join(''.join(units).split()) == ''.join(''.join(chunks).split())
        assert all(len(t.encode(c)) <= 256 for c in chunks)
    with pytest.raises(ValueError):
        pack_chunks(['   '], t)


def test_annotations_exact_match_only():
    c = {'id': 1, 'claim': 'Drug helps.', 'evidence': {'42': [{'label': 'SUPPORT', 'sentences': [0]}]}}
    assert existing_annotations('Drug helps.', 42, [c])[0]['rationales'] == c['evidence']['42']
    assert not existing_annotations('Drug does not help.', 42, [c])
    assert not existing_annotations('Drug helps.', 43, [c])
    assert evidence_ids({'evidence': {'42': [], '43': [1]}}) == [43]


def test_evaluation_uses_only_query_and_excludes_empty_gold():
    class Fake:
        ids = np.arange(1, 7)
        def scores(self, texts):
            assert texts == ['alpha', 'beta']
            return np.array([[6, 5, 4, 3, 2, 1]] * len(texts))
    cs = [{'id': 1, 'claim': 'alpha', 'evidence': {'1': [1]}},
          {'id': 2, 'claim': 'beta', 'evidence': {'6': [1]}},
          {'id': 3, 'claim': 'excluded', 'evidence': {}}]
    rows, metrics = evaluate(cs, {'keyword': Fake(), 'semantic': Fake()})
    assert len(rows) == 4
    assert all(m['n_claims'] == 2 and m['hit_at_1'] == .5 for m in metrics)
    u = paired_bootstrap(rows, cs, samples=100)
    assert all(m['lower'] == m['upper'] == 0 for m in u['metrics'].values())


def test_corpus_ids_unique_and_preserved():
    docs = load_corpus()
    assert len(docs) == 5183
    assert len({d['doc_id'] for d in docs}) == len(docs)
