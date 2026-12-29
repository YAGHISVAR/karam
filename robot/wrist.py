"""Where the wrist_roll motor's raw encoder jumps between 4095 and 0, and whether a zero is safe.

The motor may turn the long way round to cross that jump, so the jump has to lie in the
24 degrees the wrist cannot reach. Raw positions here are the encoder's own, without the homing offset.
Run as: wrist.py CALIBRATION.json   Exits with 1 if the saved zero is unsafe.
"""

import json
import sys

JOINT = "wrist_roll"
STEPS = 4096  # encoder steps per turn
MIDDLE = 2047  # the reading that means 0 degrees, once the homing offset is applied
# Measured on the leader. The official model has stops at -157.2 and 162.8 degrees, 320 apart.
TURN = 336  # degrees between the end stops
LOW, HIGH = -171.6, 169.5  # the furthest each stop was from zero, for zeros set twice from the picture
MARGIN = 2.0  # degrees to keep between an end stop and the jump


def steps(degrees: float) -> int:
    return round(degrees * STEPS / 360)


def degrees(steps_: float) -> float:
    return steps_ * 360 / STEPS


# Raw positions the zero may have, and the best one to aim for when fitting the motor.
SAFE_MIN = steps(MARGIN - LOW)
SAFE_MAX = STEPS - 1 - steps(HIGH + MARGIN)
TARGET = (SAFE_MIN + SAFE_MAX) // 2


def raw(reading: int, homing_offset: int) -> int:
    """Raw encoder position behind a motor reading."""
    return (reading + homing_offset) % STEPS


def is_safe(raw_zero: int) -> bool:
    return SAFE_MIN <= raw_zero <= SAFE_MAX


def verdict(raw_zero: int) -> str:
    if is_safe(raw_zero):
        return f"Safe: zero is at raw {raw_zero}, inside {SAFE_MIN} to {SAFE_MAX}."
    return (f"NOT SAFE: zero is at raw {raw_zero}, outside {SAFE_MIN} to {SAFE_MAX}. The encoder's jump is inside "
            f"the wrist's range.\nRefit the motor so that it reads raw {TARGET} when the hand is at zero.")


def main() -> int:
    with open(sys.argv[1]) as file:
        raw_zero = raw(MIDDLE, json.load(file)[JOINT]["homing_offset"])
    if is_safe(raw_zero):
        return 0
    print(f"Follower's wrist_roll. {verdict(raw_zero)}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
