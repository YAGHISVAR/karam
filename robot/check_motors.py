"""Check that the six motors of an SO-101 arm answer. Only reads; moves nothing.

Usage: check_motors.py PORT   (normally run through: robot/arm check <arm>)
"""

import sys

from lerobot.motors import Motor, MotorNormMode, SerialMotorsBus

JOINTS = ["shoulder_pan", "shoulder_lift", "elbow_flex", "wrist_flex", "wrist_roll", "gripper"]


def main() -> int:
    motors = {
        name: Motor(id_, "sts3215", MotorNormMode.RANGE_M100_100) for id_, name in enumerate(JOINTS, start=1)
    }
    bus = SerialMotorsBus(port=sys.argv[1], motors=motors)
    bus.connect(handshake=False)  # The handshake would stop at the first missing motor.
    missing = []
    try:
        print(f"{'ID':>2}  {'JOINT':<14} {'POSITION':>8} {'VOLTS':>6} {'TEMP C':>6}")
        for name, motor in motors.items():
            if bus.ping(name, num_retry=3) is None:
                missing.append(name)
                print(f"{motor.id:>2}  {name:<14} no answer")
                continue
            position, volts, temp = (
                bus.read(register, name, normalize=False, num_retry=3)
                for register in ("Present_Position", "Present_Voltage", "Present_Temperature")
            )
            print(f"{motor.id:>2}  {name:<14} {position:>8} {volts / 10:>6.1f} {temp:>6}")
    finally:
        bus.disconnect(disable_torque=False)

    if missing:
        print(f"\n{len(missing)} motor(s) did not answer: {', '.join(missing)}")
        print("New motors all have ID 1. If IDs were never set, run: robot/arm ids <arm>")
        print("Otherwise check the power supply and the 3-pin cable before the first missing motor.")
        return 1
    print("\nAll 6 motors answer.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
