#!/usr/bin/env bash
# Create venvs/so101 with LeRobot for the SO-101 arms.
# Needs no sudo. Everything, including Python 3.12, stays inside this project folder.
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")/.."
unset PYTHONPATH   # ROS 2 Humble puts Python 3.10 packages here

root="$PWD/venvs"
export UV_PYTHON_INSTALL_DIR="$root/python" UV_CACHE_DIR="$root/cache" UV_PYTHON_PREFERENCE=only-managed
export UV_PYTHON_INSTALL_BIN=0   # do not add a python3.12 command to ~/.local/bin

# uv fetches Python 3.12, which Ubuntu 22.04 does not ship.
if [ ! -x venvs/uv/uv ]; then
    url=https://github.com/astral-sh/uv/releases/download/0.14.0/uv-x86_64-unknown-linux-gnu.tar.gz
    mkdir -p venvs/uv
    curl -fsSL "$url" -o venvs/uv/uv.tar.gz
    curl -fsSL "$url.sha256" | awk '{print $1 "  venvs/uv/uv.tar.gz"}' | sha256sum --check --quiet
    tar -xzf venvs/uv/uv.tar.gz -C venvs/uv --strip-components=1
    rm venvs/uv/uv.tar.gz
fi
[ -x venvs/so101/bin/python ] || venvs/uv/uv venv --python 3.12 venvs/so101
# pylock.toml pins the exact version and checksum of every package.
venvs/uv/uv pip sync --python venvs/so101/bin/python robot/pylock.toml
rm -rf "$root/cache"   # downloaded packages, no longer needed
venvs/so101/bin/python -c "import lerobot, rustypot, serial; print('LeRobot', lerobot.__version__, 'is ready')"
