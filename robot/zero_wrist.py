"""Set the zero of wrist_roll (motor ID 5) only. The other five joints are not touched.

wrist_roll turns all the way round, so it has no end stops to measure: only its zero matters.
Usage: zero_wrist.py PORT CALIBRATION.json   (normally run through: robot/arm zero-wrist <arm>)
"""

import json
import sys

from lerobot.motors import Motor, MotorCalibration, MotorNormMode, SerialMotorsBus

JOINT = "wrist_roll"
MIDDLE = 2047  # the reading that means 0 degrees
DEGREES_PER_STEP = 360 / 4095


def main() -> int:
    port, calibration_file = sys.argv[1:3]
    with open(calibration_file) as file:
        saved = json.load(file)
    old = MotorCalibration(**saved[JOINT])
    bus = SerialMotorsBus(port=port, motors={JOINT: Motor(old.id, "sts3215", MotorNormMode.DEGREES)})
    bus.connect()

    def read(register: str) -> int:
        return int(bus.read(register, JOINT, normalize=False, num_retry=3))

    try:
        if read("Homing_Offset") != old.homing_offset:
            print("Note: the motor's stored zero differs from the calibration file. Both will be replaced.")
        bus.disable_torque(JOINT, num_retry=3)
        print("Turn the wrist to match docs/images/wrist_roll_zero.png.")
        input("Hold it still and press Enter to save, or Ctrl+C to cancel: ")
        before = read("Present_Position")
        try:
            offset = int(bus.set_half_turn_homings(JOINT)[JOINT])
            after = read("Present_Position")
            if read("Homing_Offset") != offset or abs(after - MIDDLE) > 20:
                raise RuntimeError(f"the motor reads {after} instead of about {MIDDLE}; was the wrist moved?")
        except BaseException:
            bus.write_calibration({JOINT: old})
            print("Failed. The old zero was put back.", file=sys.stderr)
            raise
        saved[JOINT].update(homing_offset=offset, range_min=0, range_max=4095)
        with open(calibration_file, "w") as file:
            json.dump(saved, file, indent=4)
        print(f"Saved. The zero moved by {(before - MIDDLE) * DEGREES_PER_STEP:+.1f} degrees "
              f"(offset {old.homing_offset} to {offset}).")
    except KeyboardInterrupt:
        print("\nCancelled.")
        return 1
    finally:
        bus.disconnect(disable_torque=False)
    return 0


if __name__ == "__main__":
    sys.exit(main())
