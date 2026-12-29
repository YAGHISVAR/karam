"""Print the joint positions of an SO-101 arm, one JSON line per reading. Only reads; moves nothing.

Joints are in degrees from the middle of their calibrated range; the gripper is 0 to 100 %.
Usage: stream_joints.py PORT CALIBRATION.json   (normally run through: robot/arm mirror)
"""

import json
import sys
import time

from lerobot.motors import Motor, MotorCalibration, MotorNormMode, SerialMotorsBus

RATE_HZ = 30


def main() -> int:
    port, calibration_file = sys.argv[1:3]
    with open(calibration_file) as file:
        calibration = {name: MotorCalibration(**values) for name, values in json.load(file).items()}
    motors = {
        name: Motor(c.id, "sts3215", MotorNormMode.RANGE_0_100 if name == "gripper" else MotorNormMode.DEGREES)
        for name, c in calibration.items()
    }
    bus = SerialMotorsBus(port=port, motors=motors, calibration=calibration)
    bus.connect()
    try:
        powered = [name for name in motors if bus.read("Torque_Enable", name, normalize=False, num_retry=3)]
        if powered:
            print(f"Motors are switched on and holding: {', '.join(powered)}.", file=sys.stderr)
            print("Support the arm, unplug its 12 V supply, plug it back in, then try again.", file=sys.stderr)
            return 1
        while True:
            print(json.dumps(bus.sync_read("Present_Position", num_retry=3)), flush=True)
            time.sleep(1 / RATE_HZ)
    except (KeyboardInterrupt, BrokenPipeError):
        return 0
    finally:
        bus.disconnect(disable_torque=False)  # True would write to the motors.


if __name__ == "__main__":
    sys.exit(main())
