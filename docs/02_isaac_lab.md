# Isaac Lab setup

Isaac Lab 3.1.0 with the Newton physics engine, without Isaac Sim. Used for M7 (state-based RL).
It lives in `venvs/isaaclab`, separate from the arm's `venvs/so101`.

## Install

Needs Ubuntu 22.04 or newer, NVIDIA driver 595.58.03 or newer, a Turing or newer GPU, a 3.4 GB
download and 6.4 GB of disk. CUDA does not need a separate install.

```bash
robot/install.sh   # once, fetches uv and Python 3.12
```

```bash
sim/install.sh
```

`sim/pylock.toml` pins every package. The packages come from NVIDIA, PyTorch and PyPI.

## Train the Cartpole example

Run from the project folder. `env -u PYTHONPATH` hides ROS 2's Python 3.10 packages from this one
command; ROS 2 itself is not affected.

```bash
env -u PYTHONPATH venvs/isaaclab/bin/isaaclab train --rl_library rsl_rl --task Isaac-Cartpole-Direct --num_envs 1024 --max_iterations 100 physics=newton_mjwarp
```

The first run compiles GPU code and starts slowly. Results go to `logs/rsl_rl/` (not in git).

## Watch a trained policy

Replace `<run>` with the folder name of the training run.

```bash
env -u PYTHONPATH venvs/isaaclab/bin/isaaclab play --rl_library rsl_rl --task Isaac-Cartpole-Direct --num_envs 16 --checkpoint logs/rsl_rl/cartpole_direct/<run>/model_99.pt --real-time --viz newton physics=newton_mjwarp
```

## Problems

| Problem | Cause | Fix |
|---|---|---|
| `nvidia-smi`: `Driver/library version mismatch` | Ubuntu updated the driver while the old one was still loaded | Restart the laptop |
| `Not a valid pylock.toml`: `missing field lock-version` | The `lock-version` line was deleted from the file | Restore `lock-version = "1.0"` at the top |

## Open question

The institute's V100 GPUs are older than Turing, so this default setup probably will not run on
them. Not tested. Isaac Gym is the fallback there.
