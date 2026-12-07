"""Download official data and a pinned model snapshot; never execute remote code."""
import hashlib
import json
import tarfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import urlretrieve

DATA_URL = "https://scifact.s3-us-west-2.amazonaws.com/release/latest/data.tar.gz"
MODEL_ID = "sentence-transformers/all-MiniLM-L6-v2"


def main():
    from huggingface_hub import HfApi, snapshot_download
    manifest = json.loads(Path('asset_manifest.json').read_text()) if Path('asset_manifest.json').exists() else None
    Path("data").mkdir(exist_ok=True)
    archive = Path("data/scifact.tar.gz")
    if not archive.exists():
        urlretrieve(DATA_URL, archive)
    if manifest and hashlib.sha256(archive.read_bytes()).hexdigest() != manifest['data']['sha256']['scifact.tar.gz']:
        raise ValueError('Official latest archive differs from recorded experiment. Preserve the old data and investigate the source version.')
    names = ["corpus.jsonl", "claims_train.jsonl", "claims_dev.jsonl", "claims_test.jsonl"]
    with tarfile.open(archive) as tar:
        for name in names:
            target = Path("data") / name
            if not target.exists():
                member = tar.getmember("data/" + name)
                target.write_bytes(tar.extractfile(member).read())
    manifest_path = Path("models/provenance.json")
    if manifest:
        revision = manifest['model']['revision']
    elif manifest_path.exists():
        revision = json.loads(manifest_path.read_text())["revision"]
    else:
        revision = HfApi().model_info(MODEL_ID).sha
    snapshot_download(MODEL_ID, revision=revision, local_dir="models/all-MiniLM-L6-v2",
                      allow_patterns=["*.json", "*.txt", "*.safetensors", "1_Pooling/*", "README.md"],
                      ignore_patterns=["onnx/*", "openvino/*"])
    manifest_path.write_text(json.dumps({"model_id": MODEL_ID, "revision": revision,
        "source": "https://huggingface.co/" + MODEL_ID}, indent=2) + "\n")
    provenance = {"url": DATA_URL, "retrieved_at": datetime.now(timezone.utc).isoformat(),
                  "sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                             for p in [archive] + [Path("data") / n for n in names]}}
    if manifest and provenance['sha256'] != manifest['data']['sha256']:
        raise ValueError('Local data differ from the recorded experiment; do not silently reuse modified files.')
    Path("data/provenance.json").write_text(json.dumps(provenance, indent=2) + "\n")
    print("Official dataset and pinned model available locally.")


if __name__ == "__main__":
    main()
