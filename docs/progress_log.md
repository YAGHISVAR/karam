# Progress log

Newest entry first. Record what was done, what was measured, and what went wrong.

## 2026-12-29

- Installed Isaac Lab 3.1.0 (Newton physics, no Isaac Sim) in `venvs/isaaclab`: 147 packages,
  3.35 GB download, 6.4 GB on disk. Guide: [02_isaac_lab.md](02_isaac_lab.md).
- Chose Isaac Lab for M7 instead of starting on Isaac Gym as the proposal says, to avoid building
  the SO-101 task twice. To confirm with the project guide.
- **Cartpole test passed:** 100 iterations with 1024 environments took 42 s of training on the
  RTX 4060. Mean reward rose from 0.10 to 4.93 and episode length from 9 to the full 300 steps.
- Problem: the first install stopped at once because the `lock-version` line was missing from
  `sim/pylock.toml`, deleted by mistake while editing its header. Restored it.
- Problem: Ubuntu's automatic update installed NVIDIA driver 595.112 while 595.84 was loaded, so
  `nvidia-smi` stopped working. CUDA still worked. A restart is needed.
- ROS 2 Humble checked after the install: `rclpy` loads and 456 packages are listed.

## 2026-12-28

- Full-speed `teleop` ran for over 5 minutes at 60 Hz. The arms started within 1 degree of each
  other on every joint. Motor temperatures after the run were not read, so that check is open.

## 2026-12-27

- Created the project folder and the step 1 teleoperation guide and scripts.
- Installed LeRobot 0.7.1 in `venvs/so101` (Python 3.12, CPU PyTorch).
- Both SO-101 arms are assembled; the motors were not wired to the boards at the start.
- Follower board `5C93150371` was detected over USB, but no motor answered on it with two
  motors and two cables. A motor answered at once on board `5C93148422`, which is now the
  follower's. The first board later worked on the leader with a 5 V supply, so the board is
  fine; the cause of the earlier silence (jumpers or motor power) was not confirmed.
- One USB cable was faulty: the laptop reported `error -71`.
- Follower: all six motor IDs set and the motors chained. All six answer at about 12.2 V and
  31 to 35 C. `shoulder_lift` was silent at first because of a loose 3-pin plug.
- Follower calibrated. Measured travel: shoulder_pan 243, shoulder_lift 213, elbow_flex 197,
  wrist_flex 211, gripper 131 degrees. No joint's range crosses the encoder's 0/4095 jump.
- Leader board `5C93150371` detected; its first motor answers at 5.2 V.
- Leader: all six motor IDs set, chained and calibrated. Runs at 5.2 V, 28 to 31 C.
- Leader travel is within 3 degrees of the follower on every ranged arm joint (240, 213, 197,
  209). The grippers differ (112 against 131 degrees) because the leader has a trigger; both
  are scaled to 0-100 %.
- The follower's `wrist_roll` zero was about half a turn off the leader's, because the wrists
  were turned differently in the two middle poses. Reset that one offset (-2032 to -118) with
  the wrists lined up by eye. All six joints then agreed within 6 degrees (or percent).
- `teleop-slow` failed twice at start: the follower's gripper motor stopped answering when all
  motors were powered. It worked after replacing the `wrist_roll` to `gripper` cable.
- **First teleoperation:** `teleop-slow` ran for almost 4 minutes at 60 Hz (16.8 ms per loop)
  without a communication error.
- Open problem: at the end the follower's `wrist_roll` was held about 17 degrees short of the
  leader, and reached 46 C while the other motors stayed at 35 to 40 C. Check for a tight cable
  or the claw touching something before the next run.
- After freeing the wrist, `teleop-slow` ran for 13.6 minutes at 59.6 Hz with no errors. The
  follower's wrist tracked the leader again, and teleoperation was reported fine by hand test.
  Each loop needs about 3.1 ms of its 16.7 ms.
- To check first next time: the follower's wrist looked tilted compared with the leader's.
  Find out whether it is `wrist_roll` (twist) or `wrist_flex` (up and down), then recalibrate.
- Next: run `teleop` at full speed, check motor temperatures afterwards, then pick up the cube
  and place it in the box by teleoperation.
- Adopted the revised proposal: modules M0 to M12, FYP core until April 2027 and extended
  modules from May to August 2027. Today's work covers the calibration part of M0.
