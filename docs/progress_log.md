# Progress log

Newest entry first. Each day records what was done and measured, then every problem with its cause
and solution.

## 2026-12-29

- Installed Isaac Lab 3.1.0 (Newton physics, no Isaac Sim) in `venvs/isaaclab`: 147 packages,
  3.35 GB download, 6.4 GB on disk. Guide: [02_isaac_lab.md](02_isaac_lab.md).
- Chose Isaac Lab for M7 instead of starting on Isaac Gym as the proposal says, to avoid building
  the SO-101 task twice. To confirm with the project guide.
- **Cartpole test passed:** 100 iterations with 1024 environments took 42 s of training on the
  RTX 4060. Mean reward rose from 0.10 to 4.93 and episode length from 9 to the full 300 steps.
- ROS 2 Humble checked after the install: `rclpy` loads and 456 packages are listed.
- Restarted into NVIDIA driver 595.112. A 50-iteration Cartpole run then passed (reward 0.10 to
  4.87, 32 s), so Isaac Lab works with the new driver.
- Downloaded two official SO-101 models with `sim/get_so101.py`: NVIDIA's USD for Isaac Lab and
  the makers' URDF for ROS 2. No URDF conversion is needed. Both have the same joint limits.
- **SO-101 runs in Isaac Lab:** `sim/view_so101.py` swept all six joints by 0.5 rad for 24 s of
  simulated time without errors. Largest tracking error was 6.2 degrees (`elbow_flex`).
- The real follower can travel further than the model on every joint (3 to 23 degrees on the four
  main arm joints), so the model's limits are the ones to use on the real arm.
- Built `robot/arm mirror`: the simulated arm copies the real follower, moved by hand with the
  motors off. Tested with made-up joint data only (final pose matched exactly); the follower was
  not plugged in.
- Decided to set the `wrist_roll` zero again on both arms before the mirror check. Added
  `robot/arm zero-wrist`, which changes only motor ID 5, and a picture of the correct pose drawn
  from the official models. Tested on a pretend motor only; the arms were not plugged in.
- After that: use the mirror to check joint directions and zero positions on the real arm, then build the cube
  task.
- Changed the commit email to GitHub's noreply address in all 19 commits, after making a backup.
  Files, dates and messages are unchanged; only the commit IDs are new.
- Created a private GitHub repository, `YAGHISVAR/fyp_rl`, and pushed `main` to it. Checked first
  for secrets, personal email addresses and large files; none were found.
- Named the project **Karam** (Tamil for hand or arm). Renamed the GitHub repository to
  `YAGHISVAR/karam` and the local folder from `~/fyp_rl` to `~/karam`. LeRobot loads and a
  20-iteration Cartpole training ran without errors from the new folder.
- The repository is now public, and the proposal PDF was removed from it.
- Reset the `wrist_roll` zero on both real arms with `robot/arm zero-wrist`. The follower's zero
  moved by -165.1 degrees (offset -118 to -1996) and the leader's by -162.1 (1617 to -226). Both
  moved by almost the same amount, so the arms still agree with each other within about 3 degrees.
  All 12 motors answer, at 27 to 34 C.
- Ran `robot/arm mirror` on the real follower. All six joints of the simulated arm matched by eye in
  direction and zero position, so no sign or offset correction is needed in Isaac Lab. The real
  `shoulder_pan`, `shoulder_lift` and `elbow_flex` can go slightly past the model's limits.
- Ran `teleop` at full speed with the new wrist zeros. Motor temperatures read after stopping:
  follower 33 to 36 C (`wrist_roll` 35 C, against 46 C when it was stuck on 27 December), leader
  28 to 29 C. The run lasted under 2 minutes, so the 5-minute temperature test is still to do.
  The follower's wrist turned the same way as the leader's, but this did not show the fault below.
- **Accident:** in the next full-speed `teleop` run the follower's `wrist_roll` twisted as soon as it
  started and broke a 3D-printed wrist part. It had turned more than 90 degrees when the power was
  switched off by hand, which ended the run after 5 seconds. No teleoperation until the part is replaced and the cause is dealt with.
- Photos show the follower's wrist housing (`wrist_roll_pitch_so101_v2`) cracked on both sides of
  its end-stop tab. So `wrist_roll` does have end stops, 320 degrees apart in the official model.

  ![Cracked wrist housing, seen from above](images/wrist_crack_top.jpg)
  ![Cracked wrist housing, seen from the side](images/wrist_crack_side.jpg)

- Added `robot/arm map-wrist`, which finds the end stops, the encoder's jump and the zero while the
  wrist is turned by hand. This was suggested before the accident and wrongly turned down. `zero-wrist`
  now refuses an unsafe zero on the follower, and all teleoperation commands stop if the saved zero is
  unsafe, which it is now. Tested on a pretend motor only.
- Leader: the wrist turned 435 and then 336 degrees by hand, more than the 320 its end stops should
  allow, so they cannot give its zero. Set the zero from the picture again: it moved by only -1.2
  degrees (offset -226 to -240), so the picture gives a repeatable zero.
- Mapped the leader again: 335.9 degrees, the same as before (336.0). So its end stops work and are
  336 degrees apart, 16 more than in the official model; in the first run (435) the
  wrist was pushed past a stop by mistake. Narrowed the
  follower's safe zero to raw 1902 to 2129 to allow for this.
- Third leader map: 336.3 degrees, stops at raw 3951 and 3681. From the picture's zero that is -171.6
  and +164.7 degrees; the official model has -157.2 and +162.8. One stop agrees within 2 degrees, so
  the zero is kept, and the extra travel is on the other side. The follower's safe zero is now raw
  1975 to 2198, aiming for 2086.
- Added a guard on the follower's wrist to all teleoperation commands (`robot/teleop.py`). It holds the
  wrist still when the leader's reading flips from +180 to -180 degrees, which may also have caused the
  accident, and limits the wrist's speed, force and range. Each motor now also starts by holding the
  position it is in.
- Added `robot/arm test-wrist follower`, which moves only the wrist, 10 degrees each way with low force,
  and switches it off on any error. Both were tested on a pretend motor only: blocked wrist, wrong
  direction, overheating, lost connection and Ctrl+C.
- Set the leader's zero once more from the picture: it moved by -4.7 degrees (offset -240 to -295). A
  zero set by hand is therefore good to about 5 degrees. Widened the margins for this: the follower's
  safe zero is raw 1975 to 2144, aiming for 2059.
- Next: print the housing, refit the wrist with the motor near raw 2059, map it, then test the wrist
  alone with low force and speed. The cube test waits until then.
- While the part prints: started the cube task (M7) from Isaac Lab's own `Isaac-Lift-SO101-MDP2`, which
  lifts a 3 cm cube to a target point. It ran with 4 untrained arms and random actions, without errors.
- Decided to use an asymmetric actor-critic: the simulated task gives the policy the jaws' touch force,
  which the real arm cannot measure. The critic keeps it for training; the actor will not get it.
- First short training of the original task: 64 environments, 30 iterations, 61,440 steps, 49 s including
  loading. It used about one CPU core and at most 873 MB of GPU memory. Mean reward went from 0.12 to 3.83, but
  episodes also got longer (16 to 301 steps), so this does not yet show that the arm is learning.
- Second training, 64 environments, stopped at round 211 of 300. Success rose from 0% to about 80% while the
  difficulty (and gravity with it) rose from 0 to 0.86, so the arm is learning. Most tries still start with the
  cube between the open jaws, so this mainly shows gripping and carrying, not reaching.
- Made our own version of the task, `Karam-Lift-SO101` (`sim/karam_lift.py`): the actor no longer gets touch
  force, the critic still does. Checked on the saved networks: the actor takes 230 inputs and the critic 260
  (both took 260 before). It also saves every 50 rounds. Only one test round was run, so it is not trained yet.

  > **Important: where 230 and 260 come from**
  >
  > | Input, at each moment | Numbers |
  > |---|---|
  > | Cube position (3) and rotation (4) | 7 |
  > | Target position (3) and rotation (4) | 7 |
  > | Last action, one per joint | 6 |
  > | Joint angles | 6 |
  > | Joint speeds | 6 |
  > | Position and rotation of the two jaws (2 × 7) | 14 |
  > | Touch force on the two jaws (2 × 3) | 6 |
  > | **Total** | **52** |
  >
  > The networks get the last 5 moments. With touch: 52 × 5 = **260** (critic). Without touch: 46 × 5 = **230**
  > (actor). We worked this out first, then read the size of each network's first layer from the saved
  > `model_0.pt`, and the two matched. Predict first, then run, then compare.

- First training of `Karam-Lift-SO101`, 64 environments. The heat watch stopped it at round 212 of 300; the last
  saved policy is `model_200.pt`. Compared with the original task (averages over 11 rounds):

  | Round | Success with touch | Success without | Difficulty with touch | Difficulty without |
  |---|---|---|---|---|
  | 60 | 75% | 61% | 0.10 | 0.11 |
  | 100 | 84% | 76% | 0.33 | 0.27 |
  | 140 | 88% | 78% | 0.57 | 0.50 |
  | 200 | 83% | 58% | 0.83 | 0.68 |

  The actor learns without touch, but more slowly, and its success was falling at the end while the difficulty
  was still rising. This is one run of each with few environments, so the size of the gap is not reliable yet.
- Opened the trained arm (`model_200.pt`) at full gravity. The heat watch closed it after a minute, so its success
  has not been counted yet.
- Changed direction on heat: instead of stopping a hot training, pause it and continue once it is cool (Yaghisvar's
  idea). `sim/cool_run.py` does this and `sim/max_fans.sh` keeps the fans at full speed. A 60-round training was
  paused at round 19 for 11 s by a pretend hot reading and then finished normally.
- Fans at full speed: the first method (`pwm_enable = 0`) was accepted but did not change the speed. Setting the
  laptop's fan curves to full speed worked: from about 2100, 2000 and 4200 RPM to about 6100, 5900 and 9700 RPM.
- Second training of `Karam-Lift-SO101` (around midnight): all 300 rounds in 109 s, no pauses, highest CPU 81 °C.
  The same training had reached 91 °C with automatic fans. Last policy: `2026-12-29_23-59-34/model_299.pt`.

  | Round | With touch: success, difficulty | Without, run 1 | Without, run 2 |
  |---|---|---|---|
  | 100 | 84%, 0.33 | 76%, 0.26 | 82%, 0.42 |
  | 200 | 82%, 0.83 | 58%, 0.68 | 83%, 0.83 |
  | 294 | stopped at 211 | stopped at 212 | 73%, 0.92 |

  **Important:** run 2 did as well as the original with touch, although run 1 looked clearly worse. The two runs
  had the same settings, so the difference is chance. One run is not enough to compare two methods.
- Watched `model_299.pt` at full gravity, one arm seen from the front: Yaghisvar saw it lift the cube in most tries.
  This was judged by eye, not counted, and starts with the cube on the table were not judged separately.
- Lowered the fan script from 100% to 80% power (Yaghisvar's choice): 100% ran the middle fan at up to 9700 RPM,
  which is loud and wears the fans faster over long trainings. The temperature at 80% has not been measured yet.
- Read the laptop's own fan tables. Highest power each mode uses:

  | Mode | CPU fan | GPU fan | Middle fan |
  |---|---|---|---|
  | Quiet | 32% | 32% | 56% |
  | Balanced | 51% | 41% | 78% |
  | Performance | 85% | 78% | 99% |

  So 80% is within what ASUS itself uses in performance mode, and the middle fan is meant to reach about 100%.
  We stay in balanced mode with the script at 80%: strong fans without the extra heat of performance mode.
- New rule (Yaghisvar): every training runs with the temperature check and the fans on. `sim/cool_run.py` now
  refuses to start a training if the fan script is not running.
- Plan for later (Yaghisvar): colour sorting, with two cubes and two boxes, each cube into its matching box. It
  comes after the proposal's core target of one yellow cube into one red box. The camera and simple rules would
  choose the cube and box, and the same pick-and-place policy would run twice. Colour pairs still to be decided.
- Cameras, checked against the proposal: the fixed overhead camera gives the cube and box positions (M3, core);
  the wrist camera gives the close view for grasping and is mainly for the extended part (M8).


| Problem | Cause | Solution |
|---|---|---|
| Isaac Lab install stopped at once: `missing field lock-version` | Our mistake: the line was deleted from `sim/pylock.toml` while editing its header | Restored `lock-version = "1.0"` and ran the install again |
| First Cartpole test was cut off during startup | The desktop app running it was closed | Ran it again; it passed |
| `nvidia-smi`: `Driver/library version mismatch` | Ubuntu's automatic update installed driver 595.112 while 595.84 was still loaded | Restarted the laptop |
| `wrist_roll` zero not trusted on either arm | On 27 December it was lined up by eye between the two arms, not against a reference | Reset both with `robot/arm zero-wrist`, matching the picture. Both old zeros were about 165 degrees off it |
| NVIDIA's SO-101 files were saved in long, nested folders with extra cache files | Isaac Lab's download function stores files in its own cache layout | `sim/get_so101.py` now downloads to a temporary folder and copies only the model into `models/so101/usd/` |
| Personal email address was stored in every commit | Git was set up with it, and GitHub shows commit emails | Before the first push, rewrote all 19 commits with GitHub's private noreply address and set it for this repository |
| First mirror check had no recorded movement for `wrist_roll` or the gripper | Not confirmed: they were not moved, or moved earlier than the 1,000 readings kept | Moved both again; the recorded angles then showed the movement and both matched |
| Follower's `wrist_roll` twisted at the start of `teleop` and broke a printed part | Not confirmed. Suspected: the new zero is at raw encoder position 51, only 4.5 degrees from the 0/4095 jump, and the motor may turn the long way round when it has to cross it. Our mistakes: we assumed the joint had no end stops, `zero-wrist` did not check for the jump, and the run was at full speed with no step limit | Added `map-wrist` and the safety checks. To do: replace the housing, refit the motor near raw 2059, and test with limited speed and force |
| The first version of the wrist guard was never used by teleoperation | LeRobot treats the SO-101 follower as an SO-100, so our class was put under the wrong name; it was also committed before the failed test was read | Teleoperation now creates our class directly and stops if it cannot; the whole command was tested with two pretend arms |
| `map-wrist` rejected the leader's end stops | The real stops are 336 degrees apart, but the tool only accepted the official model's 320 | It now uses the stops measured on the leader, and the safe range for the zero allows for the extra travel |
| All 12 motors silent after the accident | The power had been switched off by hand to stop the wrist | None needed; check all motors again after inspecting the arm |
| SO-101 lift task did not start: `No module named 'isaaclab_physx'` | Isaac Lab 3.1.0 renamed the module to `isaaclab_isaacsim`, but three experimental files still use the old name | `sim/lab.py` starts Isaac Lab with the old name pointing to the new module; the installed files are unchanged |
| Laptop laggy; training with 64 environments did not finish loading in 100 s | The CPU is stuck at 400 MHz (it can reach 4800 MHz), even under load. It is not hot (53 °C), and the GPU was idle. What holds it there is not known yet; the battery was at 11% and charging | Back to 4785 MHz under load the same evening, without a restart. Exact cause not confirmed; the power supply is the main suspect. If it returns, replug the charger and check the speed before training. The first guess, too many environments (2048), was not the main cause |
| CPU reached 96 °C during a 300-round training with 64 environments (GPU 72 °C) | One busy process pushes the CPU to its top speed, which makes a lot of heat | Stopped the run at round 211. Next: keep training on the slower, cooler CPU cores |
| CPU reached 91 °C again on the slower cores 12-19, in balanced mode with the fans working (average 76 °C, GPU 69 °C) | The 30 s heat test loaded only one CPU core; real training heats the GPU as well, so the test was too easy | The heat watch stopped the run. Next: `sim/cool_run.py` pauses until it is cool, with the fans at full speed (`sim/max_fans.sh`). Solved for 300 rounds: highest 81 °C, no pauses |
| Heat watch closed the viewer at 94 °C although the CPU averaged 66 °C | It reacted to a single reading, and the CPU can jump for a second when any program starts | `sim/cool_run.py` uses the average of 5 readings, and a single reading only from 95 °C |
| The trained policy from that run was lost | The task saves only every 250 rounds and the run stopped at 211; I did not check this before starting | Next: save every 50 rounds |
| No air felt at the laptop's vents, although the sensors report all three fans turning (2200 to 5600 RPM) | Not known yet | The usual fan sound was missing too, at similar sensor readings, so RPM alone does not prove air is moving. After a power-off the fans could be heard and air felt. Cause not confirmed. 30 s heat test with one busy job on CPU cores 12-19: average 61 °C, highest 68 °C. The GPU has not been tested since. Check for air by hand before long trainings |
| Renaming the folder would break both Python environments | They store the full folder path in their scripts and links | Replaced the old path in 119 files and 3 links, then tested both environments |

## 2026-12-28

- Full-speed `teleop` ran for over 5 minutes at 60 Hz. The arms started within 1 degree of each
  other on every joint. Motor temperatures after the run were not read, so that check is open.
- At rest, both wrist joints matched the leader within 0.2 degrees, so the calibration was left as
  it is. Still to check: whether the tilt seen on 27 December shows up while moving.

| Problem | Cause | Solution |
|---|---|---|
| Motor temperatures could not be read: `Device or resource busy` | Teleoperation was still running and holding both USB ports | Not solved that day: the arms were unplugged before a reading. Next time, press Ctrl+C, wait for the prompt, then run `robot/arm check follower` with the power still on |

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

| Problem | Cause | Solution |
|---|---|---|
| Python packages downloaded at only 10 to 40 KB/s | Slow connection to PyPI that day | Downloaded in parallel parts with checksum checks, and used CPU PyTorch to avoid about 2.2 GB |
| Laptop reported USB `error -71` | Faulty USB cable | Replaced the cable |
| Permission error on the USB port | The user account was not in the `dialout` group | Added it with `usermod`; `robot/arm` also picks up the group by itself |
| No motor answered on board `5C93150371` | Not confirmed (jumpers or motor power) | Used board `5C93148422` for the follower; the first board later worked on the leader |
| `shoulder_lift` did not answer in the chain | Loose 3-pin plug | Reseated the plug |
| Leader ID setup could not be restarted | Ctrl+Z had paused the first run, which kept holding the port | Stopped the paused run and started again. Use Ctrl+C to stop, not Ctrl+Z |
| Follower `wrist_roll` zero was half a turn off | The wrists were turned differently during calibration | Reset that joint's offset (-2032 to -118) |
| `teleop-slow` failed twice: gripper motor stopped answering | Bad `wrist_roll` to `gripper` cable | Replaced the cable |
| `wrist_roll` stuck 17 degrees short and reached 46 C | Wrist was not turning freely | Freed it by hand; it tracked well in the next run |
