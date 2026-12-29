# Step 1: Leader-follower teleoperation

**Goal:** move the leader arm by hand and have the follower copy it smoothly.

Run every command from the project folder (`cd ~/karam`). `robot/arm` with no
arguments lists all commands.

## Safety

- **Match each power supply to its motors.** Read the voltage on the motor labels.
  Some kits have a 12 V follower and a 7.4 V leader. A 12 V supply on 7.4 V motors
  can destroy them.
- Clamp both arms to the table and clear the space around the follower.
- **The follower goes limp when teleoperation stops or calibration starts.** Hold it, or
  rest it in a folded pose first.
- For an emergency stop, switch off the follower's power supply. Keep the switch in reach.
- Switch off power before plugging or unplugging a motor cable.

## 1. Prepare the laptop (once)

Install LeRobot:

```bash
robot/install.sh
```

Give your user access to the USB serial ports:

```bash
sudo usermod -aG dialout $USER
```

`robot/arm` works straight away. Other programs need a restart first.

## 2. Save the USB ports (once)

Power on and plug in **only the follower**:

```bash
robot/arm find follower
```

Unplug it, plug in **only the leader**:

```bash
robot/arm find leader
```

The saved name belongs to the board itself, so it stays right whichever USB socket
you use. Now plug in both arms.

## 3. Check the motors

If the motors are not wired to the board yet, go straight to section 4.

```bash
robot/arm check follower
```

```bash
robot/arm check leader
```

- **All 6 answer:** the IDs are already set. Skip to section 5.
- **Some do not answer:** if the IDs were never set, do section 4.

## 4. Set the motor IDs (once per arm, only if needed)

New motors all have ID 1, so they clash when chained together. This gives each motor its
own ID and stores it in the motor permanently.

The arm can stay assembled, but **only one motor may be connected to the board at a
time**. Unplug any 3-pin cables between the motors. If two are connected, the wrong
motor can get the ID.

With the power off, run one 3-pin cable from the board to the **gripper** motor only.
Then connect the USB cable and the power supply, and run:

```bash
robot/arm ids follower
```

The script asks for the motors in this order. For each one: power off, move the cable to
the motor it names, power on, then press Enter. Leave the USB cable in and the script
running throughout.

| Order | Motor | ID |
|---|---|---|
| 1 | gripper | 6 |
| 2 | wrist_roll | 5 |
| 3 | wrist_flex | 4 |
| 4 | elbow_flex | 3 |
| 5 | shoulder_lift | 2 |
| 6 | shoulder_pan | 1 |

With the power off, connect the chain: board → 1 → 2 → 3 → 4 → 5 → 6. Do the same for the leader:

```bash
robot/arm ids leader
```

Then repeat section 3. All 6 motors must answer on both arms.

## 5. Calibrate both arms

Watch the [calibration video](https://huggingface.co/docs/lerobot/main/en/so101#calibration-video)
first. Support the arm, because its motors are free to move.

```bash
robot/arm calibrate follower
```

1. Put every joint in the middle of its range, as in the diagram on screen. Press Enter.
2. Move each joint slowly to both of its end stops, including the gripper. Skip
   `wrist_roll`, which gets a full turn automatically.
3. Press Enter to save.

```bash
robot/arm calibrate leader
```

Use the same middle pose for both arms. A difference here becomes a constant offset
between the arms.

The results go to `robot/calibration/follower.json` and `leader.json`. To redo one, run
the command again and type `c` when asked.

## Reset only the wrist_roll zero

LeRobot does not measure the end stops of `wrist_roll` (ID 5), so its zero has to be set by hand.
This keeps the other five joints as they are. Do it on both arms, one after the other.

**Encoder jump.** The motor's raw encoder jumps from 4095 to 0 once per turn, and the motor may turn
the long way round to cross it. The wrist can reach about 336 of 360 degrees, so the jump has to be in
the 24 degrees it cannot reach: the zero must be at raw 1975 to 2144. `zero-wrist` refuses any other zero
on the follower, and teleoperation does not start with one.

Map the wrist first. This only reads; you turn the wrist gently by hand to one end stop, then to the
other. It finds the zero from the stops and says whether it is safe:

```bash
robot/arm map-wrist follower
```

If it is not safe, take the hand off the motor, turn the motor to raw 2059 (`map-wrist` shows the raw
position live), and fit the hand at its zero. Then map again and set the zero:

![Correct wrist_roll zero for both arms](images/wrist_roll_zero.png)

1. Plug in the arm's own supply (leader 5 V, follower 12 V) and its USB. Teleoperation must be off.
2. Hold the arm with the hand pointing straight forward. Turn only the wrist to match the picture:
   - Follower: moving jaw on top, fixed jaw below.
   - Leader: handle hanging straight down, trigger on top.
3. Run the command, then press Enter while holding the wrist still:

   ```bash
   robot/arm zero-wrist follower
   ```

   ```bash
   robot/arm zero-wrist leader
   ```

### Test the follower's wrist before teleoperation

Do this after any repair, first without the hand, then with it. Rest the arm on the table, keep the
gripper cable clear, and keep one hand on the 12 V switch:

```bash
robot/arm test-wrist follower
```

Only `wrist_roll` moves: 10 degrees each way at 10 degrees per second with 20 % force. The motor
switches off if the wrist is more than 6 degrees from where it should be.

During teleoperation, a guard also protects the follower's wrist. It waits until the leader's wrist
is within 15 degrees before following, stays about 10 degrees away from the end stops, turns at most 180
degrees per second at 50 % force, and holds still if the leader's reading flips from +180 to -180.
`Wrist held` on the screen says where to turn the leader's wrist.

The picture is drawn from the official models by `sim/draw_wrist_zero.py`, so the real arms and the
simulated arm share the same zero.

## 6. Teleoperate

**Put both arms in roughly the same pose first**, because the follower moves to the
leader's pose as soon as the program starts.

Start with limited steps, moving one joint at a time:

```bash
robot/arm teleop-slow
```

When every joint moves the right way, run at full speed:

```bash
robot/arm teleop
```

Or with live joint plots:

```bash
robot/arm teleop-view
```

Fold the follower down to rest, then press Ctrl+C to stop.

## Done when

- [x] All 6 motors answer on both arms
- [x] Both arms are calibrated
- [x] Every follower joint matches the leader's direction and pose
- [ ] Teleoperation runs for 5 minutes without an error or a hot motor (run `check` after)
- [ ] The cube can be picked up and put in the box by teleoperation
- [x] The loop rate shown on screen is written in the [progress log](progress_log.md)

## Problems

| Problem | Try |
|---|---|
| No USB serial device found | Use a USB cable that carries data, and check board power. If `lsusb` shows `1a86:7523` but no port appears, Ubuntu's `brltty` service has taken it; remove it with `sudo apt remove brltty` unless you use a braille display. |
| Permission denied | Restart after the `dialout` command, then check that `groups` lists `dialout`. |
| Port is busy just after plugging in | Wait 20 seconds and retry. |
| No motor answers | Check the power supply. On a Waveshare board, set both jumpers to `B` (USB). |
| Motors stop answering partway along the arm | Reseat the 3-pin cable before the first missing motor. |
| One motor drops out only when the motors are powered | Replace the 3-pin cable leading to it; reseating may not be enough. |
| `error -71` in `journalctl -k`, or the board is not detected | Replace the USB cable. |
| Follower is offset from the leader | Recalibrate both arms from the same middle pose. |
| Asked to calibrate when starting teleoperation | The motor and saved values differ. Press Enter to use the saved file. |
| Follower lags or sags in `teleop-slow` | Expected, because its steps are limited. |

Reference: [LeRobot SO-101 guide](https://huggingface.co/docs/lerobot/so101). This project
uses LeRobot 0.7.1.
