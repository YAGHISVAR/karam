# Progress log

Newest entry first. Record what was done, what was measured, and what went wrong.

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
- Next: fix the wrist, check the direction of every joint, then run `teleop` at full speed.
