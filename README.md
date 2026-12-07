# Scientific Evidence Retrieval with Semantic Search

**Yogya Koneru · DSA 495 · Individual project**

Given a scientific claim, this program finds and ranks research paper summaries (abstracts) based on how closely they relate to the claim.

We see a lot of scientific claims online, but it can be difficult to know if there is actual research supporting them. Finding the right study can take time, and we still have to read it to understand what the researchers found. I became interested in this project because I thought a program could make finding this information easier.

The goal is to rank papers containing evidence near the top. The program compares keyword search with MiniLM semantic search and returns five papers with their titles and IDs. Each result includes a similarity score and relevant sentences. Existing SciFact evidence labels may appear for exact known claim/document pairs; the program does not predict these labels or decide whether a claim is true.

To get started, follow the setup below and use `run_project.py` to enter a claim. One example is "Vitamin D supplementation reduces the risk of respiratory infections."

## Setup and data

Run these commands from the main project folder. The project was tested with **Python 3.12.16 on macOS Apple Silicon**, using the CPU. The first downloads need internet access, but no API key is required. Other platforms have not been tested.

```bash
python3.12 -m venv .project-venv
source .project-venv/bin/activate
python -m pip install -r requirements.txt
python scripts/download_assets.py
python -m pytest -q
```

The package versions are listed in [requirements.txt](requirements.txt). The download script gets the paper and claim files from the [official SciFact archive](https://scifact.s3-us-west-2.amazonaws.com/release/latest/data.tar.gz) in JSONL format. It checks file hashes and downloads the MiniLM version recorded in [asset_manifest.json](asset_manifest.json). If the source data change, the script stops instead of using a different dataset. Keep the original archive for recovery. [.gitignore](.gitignore) keeps downloaded files and environments out of Git, along with local caches.

## Methods

Each of the **5,183 documents** contains a title and full abstract. The program keeps the original IDs and sentence order. It checks for empty text and duplicate IDs, along with invalid evidence references and overlapping IDs across splits. Extra whitespace is removed when preparing embedding chunks, but the scientific wording stays the same. [Dataset statistics](results/dataset_summary.json) show the split sizes and chunk counts.

**Keyword search:** `CountVectorizer` builds its vocabulary only from the paper text. It counts lowercase Unicode words using `(?u)\b\w+\b`, including single-character tokens. It does not remove stopwords or apply stemming. The count vectors are normalized and compared using cosine similarity.

**Semantic search:** the program uses the pretrained `sentence-transformers/all-MiniLM-L6-v2` model without fine-tuning. It creates 384-dimensional embeddings. Since the model has an input limit, sentences are grouped into chunks of at most 256 tokens, including special tokens. Longer units are split by words, then by characters if needed. Each chunk embedding is normalized before the chunks are averaged equally. The average is normalized again, and claims go through the same process. CPU inference uses batch size 32 with four Torch threads. Seed 0 and deterministic operations help make the results repeatable.

Both methods put higher cosine scores first. When scores are tied, the lower paper ID comes first. The two displayed sentences are chosen by semantic relevance, so they may differ from the sentences marked as evidence in SciFact. Human labels are added only after retrieval.

## Evaluation and results

Development used 505 training claims with evidence. Two training records with the same claim text as dev records were excluded; neither had evidence. The [code settings and assets](results/method_freeze.json) were frozen before final scoring and were not tuned afterward.

The final evaluation uses all **188 dev claims with evidence** and leaves out the **112 without evidence**. The annotations determine which claims can be evaluated and whether evidence papers were found. They do not affect retrieval.

| Method | Hit@1 | Hit@3 | Hit@5 | Recall@5 |
|---|---:|---:|---:|---:|
| Word-count keyword search | 38.83% | 48.94% | 56.38% | 54.83% |
| MiniLM semantic search | 62.77% | 81.91% | 89.89% | 88.55% |

[Hit@k](results/metrics.csv) shows how often an annotated evidence paper appears in the first k results. Recall@5 measures the fraction of evidence papers found for each claim, then averages those fractions.

![Keyword and semantic retrieval results on 188 claims](results/retrieval_comparison.png)

The Hit@5 difference is 33.51 percentage points, with a paired cluster-bootstrap 95% interval of 26.09–41.05. The settings are recorded in [uncertainty results](results/uncertainty.json). The [error analysis](results/error_analysis.md) uses the smallest claim ID in each of the four outcome categories. It separates what happened from possible reasons for it. [Saved examples](results/example_outputs.json) show the full output for three queries.

## Search and checks

```bash
python run_project.py search --claim "Vitamin D supplementation reduces the risk of respiratory infections."
python run_project.py search --method keyword --claim "Activation of PPM1D suppresses p53 function."
python -m pytest -q
python scripts/verify_results.py
```

These commands should produce **7 passing tests** and **10 passing verification groups**. The checks reproduce all 376 final rankings and check the metrics. They also check the figures and confirm that evidence labels stay separate from retrieval. Blank queries are rejected. If a keyword query has no words in the vocabulary, every score is zero and papers are ordered by ID.

Search updates `dataset_summary.json`, while verification updates `verification.json`. Use a separate copy if you want to keep the original outputs unchanged.

## Reproduce

After setup, run the following commands in a separate working copy. Make sure `results_original` does not already exist:

```bash
mv results results_original
mkdir results
python run_project.py develop
python run_project.py freeze
python run_project.py evaluate
cp results_original/interpretation_notes.json results/interpretation_notes.json
python run_project.py report
python scripts/plot_results.py
python scripts/verify_results.py
```

Compare the new metrics and rankings with `results_original/`. Small floating-point differences may occur on another platform. Keep the frozen code unchanged. Evaluation stops if the recorded setup has changed or final metrics already exist. The plotting step recreates the final 300-DPI PNG and SVG. Verification needs both formats and `figure_values.csv`.

## Project map

| Path | Role |
|---|---|
| `run_project.py` | Entry point |
| `scisearch/` | `data.py`: preparation; `retrieval.py`: search; `evaluation.py`: scoring; `reporting.py`: reports |
| `scripts/` | Download assets; plot results; verify outputs |
| `tests/` | Implementation tests |
| `results/` | Saved experiments and provenance; examples and error analysis |
| `requirements.txt`, `asset_manifest.json` | Environment and asset versions |

## Sources and limitations

SciFact includes both the papers to search and annotations identifying evidence for claims. This lets me compare the program's results with papers already marked as evidence.

[SciFact](https://github.com/allenai/scifact) is described by [Wadden et al. (2020)](https://aclanthology.org/2020.emnlp-main.609/). Its [schema](https://github.com/allenai/scifact/blob/master/doc/data.md) explains the files, and its [license](https://github.com/allenai/scifact/blob/master/LICENSE.md) covers their use. Claims and annotations use CC BY 4.0. The S2ORC abstracts use ODC-By 1.0. Saved excerpts include the original paper IDs and titles.

[MiniLM](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) uses the Apache-2.0 license and was chosen because it is practical to run locally. Its earlier training included S2ORC-derived data, so it may have already encountered content from this corpus.

The 188 claims are a small selected group. These results do not show how the program handles claims without evidence annotations or when it should return no answer. The fixed corpus is mainly biomedical. It contains abstracts rather than full studies, so important information may be missing. A paper without an evidence annotation may still be useful. The keyword method uses basic word counts rather than BM25 or TF-IDF. Averaging chunks may also make specific evidence less clear in the final representation.

[AI_USE.md](AI_USE.md) describes the AI assistance and my personal validation record under the [course AI policy](https://courseweb.site/dsa495-2026/syllabus.html#ai-policy).

The original experiment was completed on November 28, 2026. The current provenance records a reproduction after reporting cleanup, using previously known results without tuning. Original source and experiment records are retained privately.
