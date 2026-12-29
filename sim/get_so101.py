"""Download the two official SO-101 models into models/so101/ (not kept in git).

urdf/  URDF, MuJoCo XML and meshes from TheRobotStudio/SO-ARM100 (Apache-2.0), at a fixed commit.
usd/   The SO-101 that Isaac Lab uses, from NVIDIA's asset server.

Run: env -u PYTHONPATH venvs/isaaclab/bin/python sim/get_so101.py
"""

import json
import shutil
import tempfile
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from isaaclab.utils.assets import retrieve_file_path
from isaaclab_assets.robots.so101 import SO101_CFG

REPO = "TheRobotStudio/SO-ARM100"
COMMIT = "141aea7bcac2744d92998e30268c413202a56f96"
FOLDER = "Simulation/SO101/"
MODELS = Path(__file__).resolve().parent.parent / "models" / "so101"


def read(url: str) -> bytes:
    with urllib.request.urlopen(url, timeout=60) as response:
        return response.read()


def get_urdf() -> None:
    tree = json.loads(read(f"https://api.github.com/repos/{REPO}/git/trees/{COMMIT}?recursive=1"))
    sizes = {f["path"]: f["size"] for f in tree["tree"] if f["type"] == "blob"}
    paths = [p for p in sizes if p.startswith(FOLDER)] + ["LICENSE"]

    def save(path: str) -> None:
        data = read(f"https://raw.githubusercontent.com/{REPO}/{COMMIT}/{path}")
        if len(data) != sizes[path]:
            raise RuntimeError(f"{path}: got {len(data)} bytes, expected {sizes[path]}")
        target = MODELS / "urdf" / path.removeprefix(FOLDER)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)

    with ThreadPoolExecutor(8) as pool:
        list(pool.map(save, paths))
    print(f"URDF: {len(paths)} files in {MODELS / 'urdf'}")


def get_usd() -> None:
    url = SO101_CFG.spawn.usd_path
    folder = MODELS / "usd"
    with tempfile.TemporaryDirectory() as cache:
        retrieve_file_path(url, download_dir=cache)  # also fetches every file the model refers to
        downloaded = Path(cache) / url.replace("://", "/")
        skip = shutil.ignore_patterns("*.lock", "*.isaaclab-cache.json")
        shutil.copytree(downloaded.parent, folder, ignore=skip, dirs_exist_ok=True)
    print("USD:", folder / downloaded.name)


if __name__ == "__main__":
    get_urdf()
    get_usd()
