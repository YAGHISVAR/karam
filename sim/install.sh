#!/usr/bin/env bash
# Create venvs/isaaclab with Isaac Lab (Newton physics, no Isaac Sim). Downloads about 3.4 GB.
# Needs no sudo. Run robot/install.sh first: it fetches uv and Python 3.12.
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")/.."
unset PYTHONPATH   # ROS 2 Humble puts Python 3.10 packages here

root="$PWD/venvs"
export UV_PYTHON_INSTALL_DIR="$root/python" UV_CACHE_DIR="$root/cache-isaaclab" UV_PYTHON_PREFERENCE=only-managed
export UV_PYTHON_INSTALL_BIN=0 UV_HTTP_TIMEOUT=300

[ -x venvs/uv/uv ] || { echo "Run robot/install.sh first" >&2; exit 1; }
[ -x venvs/isaaclab/bin/python ] || venvs/uv/uv venv --python 3.12 venvs/isaaclab
# pylock.toml pins the exact version and checksum of every package.
venvs/uv/uv pip sync --python venvs/isaaclab/bin/python sim/pylock.toml
rm -rf "$UV_CACHE_DIR"   # downloaded packages, no longer needed
venvs/isaaclab/bin/python -c "import torch; print('PyTorch', torch.__version__, 'GPU:', torch.cuda.is_available())"
