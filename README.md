# Scientific Evidence Retrieval with Semantic Search

**Yogya Koneru · DSA 495 · Individual project**

Given a scientific claim, this program finds and ranks research paper summaries (abstracts) based on how closely they relate to the claim.

We see a lot of scientific claims online, but it can be difficult to know if there is actual research supporting them. Finding the right study can take time, and we still have to read it to understand what the researchers found. I became interested in this project because I thought a program could make finding this information easier.

The goal is to rank papers containing evidence near the top. The program compares keyword search with MiniLM semantic search and returns five papers with their titles and IDs. Each result includes a similarity score and relevant sentences. Existing SciFact evidence labels may appear for exact known claim/document pairs; the program does not predict these labels or decide whether a claim is true.

To get started, follow the setup below and use `run_project.py` to enter a claim. One example is "Vitamin D supplementation reduces the risk of respiratory infections."

## Setup and data

The project was tested using **Python 3.12.16 on macOS Apple Silicon** and runs on the CPU. Internet access is needed to download the dataset and model, but no API key is needed. The project has not been tested on other platforms.

Run the following commands from the main project folder:

```bash
python3.12 -m venv .project-venv
source .project-venv/bin/activate
python -m pip install -r requirements.txt
python scripts/download_assets.py
python -m pytest -q
```

The packages and their versions are listed in [requirements.txt](requirements.txt). The download script gets the JSONL files from the [official SciFact archive](https://scifact.s3-us-west-2.amazonaws.com/release/latest/data.tar.gz) and downloads the version of MiniLM listed in [asset_manifest.json](asset_manifest.json). Additionally, the script checks file hashes to make sure the correct data is being used.

The `.gitignore` file keeps downloaded data, models, virtual environments, and caches out of the GitHub repository.

## Methods

The dataset contains **5,183 research papers** with their titles and abstracts. The program checks for duplicate IDs, empty titles and abstracts, invalid evidence references, and overlapping IDs between splits. The original paper IDs and sentence order are kept, and extra whitespace is removed when creating chunks for the embeddings.

More information about the dataset can be found in [dataset_summary.json](results/dataset_summary.json).

### Keyword search

Keyword search uses `CountVectorizer` to create a vocabulary from the research papers. It converts words to lowercase and counts how often they appear using the pattern `(?u)\b\w+\b`. Stopwords are not removed, and stemming is not used.

The word-count vectors are normalized, and cosine similarity is used to find how closely each paper relates to the claim.

### Semantic search

Semantic search uses the pretrained `sentence-transformers/all-MiniLM-L6-v2` model without fine-tuning. The model converts text into embeddings with 384 dimensions.

Since some abstracts are too long for the model, the text is split into chunks of at most 256 tokens, including special tokens. The embeddings for each chunk are normalized and averaged together to create one embedding for each paper. This embedding is then normalized again. The claims go through the same process.

The model runs on the CPU with a batch size of 32, four Torch threads, and a seed of 0. Deterministic operations are used to help reproduce the results.

### Ranking

Both methods use cosine similarity to rank the papers from highest to lowest score. If two papers have the same score, the paper with the lower ID comes first.

The two sentences shown for each paper are selected using semantic similarity. These sentences may be different from the ones marked as evidence in SciFact. Evidence labels are only added after the papers have been retrieved.

## Evaluation and results

During development, I used 505 training claims containing evidence. Two training records that had the same claim text as records in the development split were excluded. Neither of these records contained evidence.

The methods were finalized before the original final evaluation. The current [experiment settings](results/method_freeze.json) are from a reproduction of the original experiment without any additional tuning.

For the final evaluation, I used the **188 claims with evidence** from the SciFact development split. The other 112 claims were not included because they did not have evidence annotations.

The evidence annotations are used to check whether the program found the correct papers and are not used to retrieve the papers.

| Method | Hit@1 | Hit@3 | Hit@5 | Recall@5 |
|---|---:|---:|---:|---:|
| Word-count keyword search | 38.83% | 48.94% | 56.38% | 54.83% |
| MiniLM semantic search | 62.77% | 81.91% | 89.89% | 88.55% |

Hit@k measures how often at least one paper marked as evidence is found within the first k results. Recall@5 measures the fraction of evidence papers found within the first five results for each claim and averages these values.

![Keyword and semantic retrieval results on 188 claims](results/retrieval_comparison.png)

Semantic search performed better than keyword search across all four metrics. The difference in Hit@5 was 33.51 percentage points, with a paired cluster-bootstrap 95% confidence interval of 26.09–41.05 percentage points.

The [error analysis](results/error_analysis.md) looks at the claim with the lowest ID in each of the four outcome categories to better understand where each method worked well and where it struggled.

Additional results can be found in:

- [Evaluation metrics](results/metrics.csv)
- [Uncertainty analysis](results/uncertainty.json)
- [Example outputs](results/example_outputs.json)

## Search and checks

The following commands can be used to search for papers and check the results:

```bash
python run_project.py search --claim "Vitamin D supplementation reduces the risk of respiratory infections."
python run_project.py search --method keyword --claim "Activation of PPM1D suppresses p53 function."
python -m pytest -q
python scripts/verify_results.py
```

There are **7 tests and 10 verification groups** that should pass. These checks reproduce all 376 final rankings, check the metrics and figures, and make sure the evidence labels are not being used to retrieve papers.

The program does not accept empty queries. If a keyword query has no words in the vocabulary, all similarity scores will be zero and the papers will be ranked by ID.

Searching updates `dataset_summary.json`, and verification updates `verification.json`. Use a separate copy of the project if you want to keep the original results unchanged.

## Reproduce

After completing the setup, run the following commands in a separate copy of the project. Make sure `results_original` does not already exist.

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

The new metrics and rankings can be compared with the original results in `results_original/`. There may be small numerical differences when running the program on other platforms.

The evaluation stops if the frozen setup has changed or if final metrics already exist. The plotting script creates the PNG and SVG figures, which are checked along with `figure_values.csv` during verification.

The original experiment was completed on November 28, 2026. I later had the experiment reproduced after removing unnecessary code, without changing the retrieval methods or results. The original records are kept privately.

## Project map

| Path | Purpose |
|---|---|
| `run_project.py` | Main entry point |
| `scisearch/data.py` | Data preparation and validation |
| `scisearch/retrieval.py` | Keyword and semantic search |
| `scisearch/evaluation.py` | Evaluation and metrics |
| `scisearch/reporting.py` | Creates reports and examples |
| `scripts/` | Downloads data and models, creates figures, and checks results |
| `tests/` | Tests the code |
| `results/` | Saved results, figures, examples, and error analysis |
| `requirements.txt` | Required packages and versions |
| `asset_manifest.json` | Dataset and model versions |

## Sources and limitations

I chose SciFact because it contains research papers along with annotations that show which papers contain evidence for a claim. This allows me to compare the papers found by each method with the papers already marked as evidence.

[SciFact](https://github.com/allenai/scifact) was introduced by [Wadden et al. (2020)](https://aclanthology.org/2020.emnlp-main.609/). The structure of the dataset is explained in its [schema](https://github.com/allenai/scifact/blob/master/doc/data.md). The claims and annotations use the CC BY 4.0 license, and the S2ORC abstracts use the ODC-By 1.0 license. More information can be found in the [SciFact license](https://github.com/allenai/scifact/blob/master/LICENSE.md). Saved excerpts include the original paper IDs and titles.

I chose [MiniLM](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) because it can run locally without needing a lot of computing power. The model uses the Apache-2.0 license. Since some of its training data came from S2ORC, the model may have already seen some of the papers in this dataset.

One limitation of this project is that the evaluation only uses 188 claims containing evidence. This means the results do not show how well the program handles claims without evidence or when it should return no results.

Additionally, most of the research papers in the dataset are related to biomedical topics. The program only searches abstracts rather than full research papers, so some important information may be missing. There may also be papers that contain useful information but are not marked as evidence.

Another limitation is that keyword search uses basic word counts rather than methods such as BM25 or TF-IDF. Averaging the embeddings from different chunks may also make it harder for semantic search to find specific information within a paper.

Overall, finding research papers related to a claim does not automatically mean that the papers support the claim. The purpose of this project is to make finding relevant research easier, not to decide whether a claim is true or false.
