"""Download the OpenWhistle datasets (CC BY 4.0) into data/. Safe to re-run: finished files are skipped.

    python scripts/download_openwhistle.py                 # everything, ~90 GB
    python scripts/download_openwhistle.py classification  # just the labelled whistles, ~4.6 GB
"""
import sys
from pathlib import Path

from huggingface_hub import snapshot_download

DATA = Path(__file__).resolve().parent.parent / "data" / "openwhistle"

# Pinned to exact commits so results stay reproducible if the authors update the data.
# Ordered small-to-useful first, so you can start work before the big one finishes.
REVISIONS = {
    "classification": ("dolphinteam/OpenWhistle-Classification-Finetuning", "1026daf811f1f134d98a977e0cdd1e1129692497"),
    "detection": ("dolphinteam/OpenWhistle-Detection-Finetuning", "7fe48c117164920b4af873ac0c0e364a0d887568"),
    "cnn": ("dolphinteam/OpenWhistle-CNN", "bd8363f9011bd378c946a16347328e332bbc9668"),
    "pretraining": ("dolphinteam/OpenWhistle-Pretraining", "54c553f64910e23a8d4d65365d9bb87248b5ccf6"),
}


def main() -> None:
    wanted = sys.argv[1:] or list(REVISIONS)
    unknown = set(wanted) - set(REVISIONS)
    if unknown:
        sys.exit(f"Unknown dataset(s) {sorted(unknown)}; choose from {list(REVISIONS)}")
    for name in wanted:
        repo, sha = REVISIONS[name]
        print(f"== {name}: {repo}@{sha[:8]}", flush=True)
        snapshot_download(repo, repo_type="dataset", revision=sha, local_dir=DATA / name, max_workers=4)
        print(f"== {name}: done", flush=True)


if __name__ == "__main__":
    main()
