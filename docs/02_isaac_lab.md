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

## SO-101 model

Download both official models into `models/so101/` (47 MB, not in git):

```bash
env -u PYTHONPATH venvs/isaaclab/bin/python sim/get_so101.py
```

- `usd/so101_new_calib.usda`: NVIDIA's model with system-identified motor settings, for Isaac Lab.
- `urdf/so101_new_calib.urdf`: from `TheRobotStudio/SO-ARM100`, for ROS 2.

Watch the arm sweep one joint at a time (simulation only, the real arm does not move):

```bash
env -u PYTHONPATH venvs/isaaclab/bin/python sim/view_so101.py
```

Joint limits, in degrees. The USD and URDF limits are the same.

| Joint | Model limits | Model travel | Real follower travel |
|---|---|---|---|
| shoulder_pan | -110 to 110 | 220 | 243 |
| shoulder_lift | -100 to 100 | 200 | 213 |
| elbow_flex | -96.8 to 96.8 | 194 | 197 |
| wrist_flex | -95 to 95 | 190 | 211 |
| wrist_roll | -157.2 to 162.8 | 320 | not measured (LeRobot assumes a full turn) |
| gripper | -10 to 100 | 110 | 131 |

## Check the model against the real arm

The simulated arm copies the real follower while you move it by hand. The program only reads
positions; it never switches the motors on.

1. Plug in the follower's 12 V supply and USB. Hold the arm: it is limp.
2. Start it, and wait about 30 s for the window:

   ```bash
   robot/arm mirror
   ```

3. Move one joint at a time and compare with the window. Ctrl+C stops it.

The terminal prints each joint's angle every second. `*` means the real joint is outside the
model's limits, and the model stops at its limit. The gripper's angle is approximate: its 0 to
100 % is spread over the model's range.

Result on 29 December 2026, compared by eye while moving the follower by hand:

| Joint | Moved through (degrees) | Same direction | Same zero position |
|---|---|---|---|
| shoulder_pan | -119 to 118 | yes | yes |
| shoulder_lift | -106 to 3 | yes | yes |
| elbow_flex | -98 to 98 | yes | yes |
| wrist_flex | -47 to 74 | yes | yes |
| wrist_roll | -97 to 70 | yes | yes |
| gripper | closed to open | yes | yes |

## Cube lifting task

Isaac Lab has a task for this arm, `Isaac-Lift-SO101-MDP2`: pick up a 3 cm cube and carry it to a target
point. Start it through `sim/lab.py`, which fixes a renamed module. This shows four untrained arms making
random moves:

```bash
env -u PYTHONPATH venvs/isaaclab/bin/python sim/lab.py random_agent --task Isaac-Lift-SO101-MDP2 --num_envs 4 --viz newton
```

| The policy sees | Real arm |
|---|---|
| Joint angles and speeds | Yes, from the motor encoders |
| Cube position | Needs the overhead camera |
| Target position | Yes, we choose it |
| Jaw positions | Yes, calculated from the joint angles |
| Jaw touch force | No, so only the critic gets it in our version |

Our version is `Karam-Lift-SO101`, in `sim/karam_lift.py`. The actor (used on the real arm) takes 230 inputs
without touch force. The critic (used only in training) takes 260 with it.

Training heats this laptop to 90 °C, so train like this. First set the fans to 80% power, in a terminal of
their own. They go back to automatic when the training ends:

```bash
sudo sim/max_fans.sh
```

Then train. `cool_run.py` refuses to start a training while the fans are not on. It uses the slower CPU cores and pauses the training when it gets hot (CPU average 85 °C
over 5 s, CPU 95 °C at any moment, or GPU 80 °C). It continues from the same step at 65 °C (GPU 60 °C):

```bash
python3 sim/cool_run.py env -u PYTHONPATH venvs/isaaclab/bin/python sim/lab.py train --rl_library rsl_rl --task Karam-Lift-SO101 --num_envs 64 --max_iterations 300
```

To watch a trained arm at full gravity, seen from the front (put in the folder and file of the policy):

```bash
python3 sim/cool_run.py env -u PYTHONPATH venvs/isaaclab/bin/python sim/lab.py play --rl_library rsl_rl --task Karam-Lift-SO101 --num_envs 1 --viz newton --real-time --checkpoint logs/rsl_rl/karam_lift/FOLDER/model_299.pt
```

## Problems

| Problem | Cause | Fix |
|---|---|---|
| `nvidia-smi`: `Driver/library version mismatch` | Ubuntu updated the driver while the old one was still loaded | Restart the laptop |
| `Not a valid pylock.toml`: `missing field lock-version` | The `lock-version` line was deleted from the file | Restore `lock-version = "1.0"` at the top |

## Open question

The institute's V100 GPUs are older than Turing, so this default setup probably will not run on
them. Not tested. Isaac Gym is the fallback there.
