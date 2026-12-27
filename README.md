# Sim-to-Real RL Pick-and-Place on the SO-101

Train a policy in simulation to pick up a yellow cube and place it in a red box,
then run it on a real SO-101 arm.

Yaghisvar R, B.Tech Instrumentation and Control Engineering, NIT Tiruchirappalli.

## Status

| Step | Work | State |
|---|---|---|
| 1 | Leader-follower teleoperation ([guide](docs/01_teleoperation.md)) | In progress |
| 2 | Simulation: SO-101 model, reach, lift, pick-and-place | Not started |
| 3 | System identification: latency, backlash, friction, gains | Not started |
| 4 | Fixed camera calibration, cube and box detection | Not started |
| 5 | State-based policy on the real arm (Level 1) | Not started |
| 6 | Experiments, ablations, scripted baseline | Not started |
| 7 | Vision-based policy (Level 2) | Not started |

## Layout

| Path | Contents |
|---|---|
| `docs/` | Proposal, one numbered guide per step, and the [progress log](docs/progress_log.md) |
| `robot/` | Everything that talks to the real arms |
| `robot/arm` | One command for all arm tasks; run it with no arguments for help |
| `robot/calibration/` | Calibration of both arms, kept in git |
| `venvs/so101/` | Python 3.12 environment for the arms, made by `robot/install.sh`; not in git |

Each later step gets its own top-level folder (`sim/`, `sysid/`, `perception/`,
`deploy/`, `experiments/`) and guide when it starts.
