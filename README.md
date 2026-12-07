# Scientific Evidence Retrieval with Semantic Search

**Yogya Koneru · DSA 495 · Individual project**

Given a scientific claim, this program finds and ranks research paper summaries (abstracts) based on how closely they relate to the claim.

We see a lot of scientific claims online, but it can be difficult to know if there is actual research supporting them. Finding the right study can take time, and we still have to read it to understand what the researchers found. I became interested in this project because I thought a program could make finding this information easier.

The goal is to rank papers containing evidence near the top. The program compares keyword search with MiniLM semantic search and returns five papers with their titles and IDs. Each result includes a similarity score and relevant sentences. Existing SciFact evidence labels may appear for exact known claim/document pairs; the program does not predict these labels or decide whether a claim is true.

To get started, follow the setup below and use `run_project.py` to enter a claim. One example is "Vitamin D supplementation reduces the risk of respiratory infections."

## Setup and data

The project was tested using **Python 3.12.16 on macOS Apple Silicon** and runs on the CPU. Internet access is required to initially download the dataset and model, but no API key is needed. Other platforms have not been tested.

Run the following commands from the main project folder:

```bash
python3.12 -m venv .project-venv
source .project-venv/bin/activate
python -m pip install -r requirements.txt
python scripts/download_assets.py
python -m pytest -q
```

The required packages and their versions can be found in [requirements.txt](requirements.txt). The download script obtains the JSONL files from the [official SciFact archive](https://scifact.s3-us-west-2.amazonaws.com/release/latest/data.tar.gz) and downloads the version of MiniLM listed in [asset_manifest.json](asset_manifest.json). Additionally, the script checks file hashes to make sure the correct dataset is being used.

The `.gitignore` file prevents downloaded data, models, virtual environments, and caches from being uploaded to GitHub.

## Methods

The dataset contains **5,183 research papers**, each containing a title and abstract. The program checks for duplicate IDs, empty titles and abstracts, invalid evidence references, and overlapping IDs between data splits. The original paper IDs and sentence order are preserved. Extra whitespace is removed when creating embedding chunks.

Additional information about the dataset can be found in [dataset_summary.json](results/dataset_summary.json).

### Keyword search

Keyword search uses `CountVectorizer` to create a vocabulary from the research papers. The program converts words to lowercase and counts how often they appear using the pattern `(?u)\b\w+\b`. No stopwords are removed, and stemming is not used.

The word-count vectors are normalized, and cosine similarity is used to determine how closely each paper relates to the claim.

### Semantic search

Semantic search uses the pretrained `sentence-transformers/all-MiniLM-L6-v2` model without fine-tuning. The model converts text into 384-dimensional embeddings.

Since some abstracts exceed the model's input limit, the text is divided into chunks of at most 256 tokens, including special tokens. The embeddings for each chunk are normalized and averaged to create a single embedding for each paper. This embedding is then normalized again. Claims are processed using the same approach.

The model runs on the CPU with a batch size of 32, four Torch threads, and a seed of 0. Deterministic operations are used to help reproduce the results.

### Ranking

Both methods rank papers based on cosine similarity, with higher scores appearing first. If two papers have the same score, the paper with the lower ID appears first.

The two displayed sentences are selected based on semantic similarity and may differ from the sentences marked as evidence in SciFact. Evidence labels are only added after retrieval and do not influence the rankings.

## Evaluation and results

During development, I used 505 training claims containing evidence. Two training records that shared the same claim text as records in the development split were excluded. Neither contained evidence.

The original experiment's methods were finalized before the final evaluation. The current [experiment settings](results/method_freeze.json) record the reproduction of that experiment without additional tuning.

The final evaluation uses **188 claims with evidence** from the SciFact development split. The remaining 112 claims were excluded because they did not have evidence annotations.

The evidence annotations are used to evaluate whether the program found the correct papers, but they are not used during retrieval.

| Method | Hit@1 | Hit@3 | Hit@5 | Recall@5 |
|---|---:|---:|---:|---:|
| Word-count keyword search | 38.83% | 48.94% | 56.38% | 54.83% |
| MiniLM semantic search | 62.77% | 81.91% | 89.89% | 88.55% |

Hit@k measures how often at least one paper marked as evidence appears within the first k results. Recall@5 measures the fraction of evidence papers found within the first five results, averaged across all evaluated claims.

![Keyword and semantic retrieval results on 188 claims](results/retrieval_comparison.png)

Semantic search performed better than keyword search across all four metrics. The difference in Hit@5 was 33.51 percentage points, with a paired cluster-bootstrap 95% confidence interval of 26.09–41.05 percentage points.

Additional results can be found in:

- [Evaluation metrics](results/metrics.csv)
- [Uncertainty analysis](results/uncertainty.json)
- [Error analysis](results/error_analysis.md)
- [Example outputs](results/example_outputs.json)

The error analysis examines the claim with the lowest ID in each of the four outcome categories to better understand where each method succeeds or fails.

## Search and checks

The following commands can be used to search for papers and verify the results:

```bash
python run_project.py search --claim "Vitamin D supplementation reduces the risk of respiratory infections."
python run_project.py search --method keyword --claim "Activation of PPM1D suppresses p53 function."
python -m pytest -q
python scripts/verify_results.py
```

There are **7 tests and 10 verification groups** that should pass. These checks reproduce all 376 final rankings, verify the metrics and figures, and check that evidence labels do not influence retrieval.

The program rejects empty queries. If a keyword query contains no words from the vocabulary, all similarity scores will be zero and the papers will be ranked by ID.

Searching updates `dataset_summary.json`, while verification updates `verification.json`. Use a separate copy of the project to keep the original results unchanged.

## Reproduce

After completing the setup, run the following commands in a separate copy of the project. Make sure a folder named `results_original` does not already exist.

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

The new metrics and rankings can then be compared with the original results in `results_original/`. Small numerical differences may occur on other platforms.

The evaluation will stop if the frozen settings have changed or final metrics already exist. The plotting script generates the PNG and SVG figures, which are checked alongside `figure_values.csv` during verification.

The original experiment was completed on November 28, 2026, and was later reproduced after code cleanup without changing the retrieval methods or results. The original records are retained privately.

## Project map

| Path | Purpose |
|---|---|
| `run_project.py` | Main entry point |
| `scisearch/data.py` | Data preparation and validation |
| `scisearch/retrieval.py` | Keyword and semantic search |
| `scisearch/evaluation.py` | Evaluation metrics and analysis |
| `scisearch/reporting.py` | Generates reports and examples |
| `scripts/` | Downloads assets, creates figures, and verifies results |
| `tests/` | Tests the implementation |
| `results/` | Contains saved results, figures, error analysis, and experiment records |
| `requirements.txt` | Required packages and versions |
| `asset_manifest.json` | Dataset and model versions |

## Sources and limitations

I chose SciFact because it contains both research papers and annotations identifying which papers contain evidence for a claim. This allows me to compare the papers retrieved by each method with papers already marked as evidence.

[SciFact](https://github.com/allenai/scifact) was introduced by [Wadden et al. (2020)](https://aclanthology.org/2020.emnlp-main.609/). Its [schema](https://github.com/allenai/scifact/blob/master/doc/data.md) explains the structure of the dataset. The claims and annotations use the CC BY 4.0 license, while the S2ORC abstracts use the ODC-By 1.0 license. Additional information can be found in the [SciFact license](https://github.com/allenai/scifact/blob/master/LICENSE.md). Saved excerpts include the original paper IDs and titles.

I chose [MiniLM](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) because it can run locally without requiring a large amount of computing power. The model uses the Apache-2.0 license. Since its training included data derived from S2ORC, it may have previously encountered some of the papers in this dataset.

One limitation of this project is that the evaluation only uses 188 claims containing evidence. Therefore, the results do not show how well the program handles claims without evidence or when it should return no results.

Additionally, most of the papers in the dataset are related to biomedical topics. The program only searches abstracts rather than full research papers, meaning some important information may be missing. Papers that are not marked as evidence may still contain useful information.

The keyword method uses basic word counts rather than more advanced methods such as BM25 or TF-IDF. Averaging embeddings from multiple chunks may also make it more difficult to capture specific information within an abstract.

Overall, finding a research paper related to a scientific claim does not necessarily mean that the paper supports the claim. The purpose of this program is to make finding relevant research easier rather than determine whether a claim is true or false.
