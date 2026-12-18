#!/usr/bin/env bash
# One-step setup on a new machine: Python env, labelled audio (if missing), then JupyterLab on notebook 03.
#   ./scripts/run_notebooks.sh               # set up and open
#   ./scripts/run_notebooks.sh --setup-only  # set up, don't launch
set -euo pipefail
cd "$(dirname "$0")/.."

if [ ! -x .venv/bin/python ]; then
  if command -v uv >/dev/null 2>&1; then
    uv venv -q .venv --python 3.11
    VIRTUAL_ENV=.venv uv pip install -q -r requirements.txt jupyterlab
  else
    python3 -m venv .venv
    .venv/bin/pip install -q -r requirements.txt jupyterlab
  fi
fi

if ! ls data/openwhistle/classification/unbalanced/*.parquet >/dev/null 2>&1; then
  echo "Downloading labelled OpenWhistle audio (~4.6 GB) into data/openwhistle/classification ..."
  .venv/bin/python scripts/download_openwhistle.py classification
fi

[ "${1:-}" = "--setup-only" ] && { echo "Setup done."; exit 0; }
exec .venv/bin/jupyter lab notebooks/03_yosefa.ipynb
