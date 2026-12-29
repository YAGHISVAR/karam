"""Map the turn of wrist_roll (motor ID 5): its end stops, the encoder's jump and its zero.

Only reads. The motor must be switched off; you turn the wrist by hand.
Usage: map_wrist.py PORT CALIBRATION.json   (normally run through: robot/arm map-wrist <arm>)
"""

import json
import select
import sys
from pathlib import Path

from lerobot.motors import Motor, MotorNormMode, SerialMotorsBus

from wrist import HIGH, JOINT, LOW, MIDDLE, STEPS, TARGET, degrees, raw, steps, verdict

SPAN = HIGH - LOW  # degrees between the end stops
TOLERANCE = 10  # degrees


def record(read, stopped) -> tuple[int, int, int]:
    """Follow the wrist until stopped() is true.

    Returns the first raw position, and how far below and above it the wrist went, in steps.
    """
    first = last = read()
    turned = low = high = 0
    while not stopped():
        now = read()
        # The shorter way round is the way it moved; this counts on through the jump.
        turned += (now - last + STEPS // 2) % STEPS - STEPS // 2
        last = now
        low, high = min(low, turned), max(high, turned)
        print(f"\rraw {now:4d}   turned through {degrees(high - low):5.1f} degrees ", end="", flush=True)
    print()
    return first, low, high


def report(first: int, low: int, high: int, saved_zero: int, driven: bool) -> None:
    span = degrees(high - low)
    if driven:
        print(f"\nSaved zero. {verdict(saved_zero)}")
    if span < SPAN - TOLERANCE:
        print(f"\nThe wrist turned {span:.0f} degrees, but its end stops are {SPAN:.0f} apart. "
              "Turn it gently to both stops to find the zero.")
        return
    if span > SPAN + TOLERANCE:
        print(f"\nThe wrist turned {span:.0f} degrees, further than the end stops should allow ({SPAN:.0f}). "
              "They did not stop it, so they cannot give the zero. Set it from the picture instead.")
        if driven:
            print(f"If the hand is off the motor: turn the motor to raw {TARGET}, then fit the hand.")
        return
    # Use both stops, so that a small error in the span is shared between them.
    zero = (first + (low + steps(-LOW) + high - steps(HIGH)) // 2) % STEPS
    off = degrees((saved_zero - zero + STEPS // 2) % STEPS - STEPS // 2)
    print(f"\nEnd stops {span:.0f} degrees apart, at raw {(first + low) % STEPS} and {(first + high) % STEPS}.")
    print(f"Zero from the end stops. {verdict(zero)}" if driven else f"Zero from the end stops: raw {zero}.")
    print(f"The saved zero is {off:+.1f} degrees from it.")


def main() -> int:
    port, calibration_file = sys.argv[1:3]
    with open(calibration_file) as file:
        saved = json.load(file)[JOINT]
    bus = SerialMotorsBus(port=port, motors={JOINT: Motor(saved["id"], "sts3215", MotorNormMode.DEGREES)})
    bus.connect()

    def read(register: str) -> int:
        return int(bus.read(register, JOINT, normalize=False, num_retry=3))

    try:
        if read("Torque_Enable"):
            print("The wrist motor is switched on. Support the arm, unplug its supply and plug it back in, "
                  "then try again.", file=sys.stderr)
            return 1
        offset = read("Homing_Offset")
        if offset != saved["homing_offset"]:
            print("Note: the motor's stored zero differs from the calibration file.")
        print("Turn the wrist slowly by hand to one end stop, then to the other. Never force it or pull the cable.")
        print("Press Enter when done.")
        first, low, high = record(lambda: raw(read("Present_Position"), offset),
                                  lambda: select.select([sys.stdin], [], [], 0.02)[0])
        report(first, low, high, raw(MIDDLE, saved["homing_offset"]),
               driven=Path(calibration_file).stem == "follower")
    except KeyboardInterrupt:
        print("\nCancelled.")
        return 1
    finally:
        bus.disconnect(disable_torque=False)
    return 0


if __name__ == "__main__":
    sys.exit(main())
