# Karam: Sim-to-Real RL Pick-and-Place on the SO-101

Train a policy entirely in simulation to pick up a yellow cube and place it in a red box,
run it on a real SO-101 arm, and measure what closes the sim-to-real gap. A classical control
and planning pipeline on the same arm is the baseline.

Yaghisvar R, B.Tech Instrumentation and Control Engineering, NIT Tiruchirappalli.

## Status

RL and sim-to-real (M7, M9) come first if time is short.

| Module | Work | When | State |
|---|---|---|---|
| M0 | Setup and bring-up ([teleoperation guide](docs/01_teleoperation.md)) | Late Dec 2026 | In progress: calibration and teleoperation work; ROS 2 driver, URDF and safety layer to do |
| M1 | Kinematics: FK, IK, Jacobian | Late Dec 2026 | Not started |
| M2 | System identification and actuator model | Jan 2027 | Not started |
| **M7** | **State-based RL in simulation** ([Isaac Lab setup](docs/02_isaac_lab.md)) | Jan to Feb 2027 | Isaac Lab works and the SO-101 model runs in it; cube task to do |
| M3 | Camera calibration and perception | Feb 2027 | Waiting for the overhead camera |
| M4 | Kalman filters | Feb 2027 | Not started |
| M5 | PID, LQR and MPC | Feb 2027 | Not started |
| M6 | Motion planning, classical baseline | Mar 2027 | Not started |
| **M9** | **Sim-to-real transfer and ablations** | Mar 2027 | Not started |
| M12 | Experiments, report and paper | Apr 2027 | Not started |
| M8 | Vision-based RL (extended) | May to Jun 2027 | Not started |
| M11 | CUDA and NVIDIA Warp (extended) | May to Jun 2027 | Not started |
| M10 | Real-world RL fine-tuning (extended) | Jul to Aug 2027 | Not started |

## Layout

| Path | Contents |
|---|---|
| `docs/` | Guides and the [progress log](docs/progress_log.md) |
| `robot/` | Everything that talks to the real arms |
| `robot/arm` | One command for all arm tasks; run it with no arguments for help |
| `robot/calibration/` | Calibration of both arms, kept in git |
| `venvs/so101/` | Python 3.12 environment for the arms, made by `robot/install.sh`; not in git |
| `sim/` | Isaac Lab install, SO-101 model download and viewer |
| `models/` | Downloaded SO-101 models; not in git |
| `venvs/isaaclab/` | Python 3.12 environment for simulation, made by `sim/install.sh`; not in git |
| `logs/` | Training runs; not in git |

Each later module gets its own top-level folder and guide when it starts.
