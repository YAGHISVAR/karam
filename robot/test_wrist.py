"""Move only the follower's wrist_roll (motor ID 5) 10 degrees each way, slowly and with low force.

Stops and switches the motor off as soon as the wrist is not where it should be.
Usage: test_wrist.py PORT CALIBRATION.json   (normally run through: robot/arm test-wrist follower)
"""

import json
import sys
import time

from lerobot.motors import Motor, MotorNormMode, SerialMotorsBus

from wrist import JOINT, MIDDLE, degrees, is_safe, raw, steps, verdict

SWING = 10  # degrees each way
SPEED = 10  # degrees per second
RATE_HZ = 20
MAX_ERROR = 6  # degrees between where the wrist is and where it should be
MAX_START = 30  # degrees from zero
MAX_TEMPERATURE = 50  # C
# The motor's own limits, a second barrier. The switched-off motor forgets them without power.
LIMITS = {"Torque_Limit": 200, "Goal_Velocity": steps(2 * SPEED), "Acceleration": 10}  # force is of 1000


class Stopped(Exception):
    pass


def main() -> int:
    port, calibration_file = sys.argv[1:3]
    with open(calibration_file) as file:
        saved = json.load(file)[JOINT]
    zero = raw(MIDDLE, saved["homing_offset"])
    if not is_safe(zero):
        print(verdict(zero), file=sys.stderr)
        return 1
    bus = SerialMotorsBus(port=port, motors={JOINT: Motor(saved["id"], "sts3215", MotorNormMode.DEGREES)})
    bus.connect()

    def read(register: str) -> int:
        return int(bus.read(register, JOINT, normalize=False, num_retry=2))

    def write(register: str, value: int) -> None:
        bus.write(register, JOINT, value, normalize=False, num_retry=2)

    def find_start() -> int:
        position = read("Present_Position")
        away = degrees(position - MIDDLE)
        if abs(away) > MAX_START:
            raise Stopped(f"the wrist is {away:+.0f} degrees from zero. Turn it to within {MAX_START} and try again")
        return position

    def go(angle: float) -> None:
        """Aim at an angle from the start, wait one tick, and check that the wrist is there."""
        write("Goal_Position", start + steps(angle))
        time.sleep(1 / RATE_HZ)
        now = degrees(read("Present_Position") - start)
        print(f"\rgoal {angle:+6.1f}   wrist {now:+6.1f} degrees ", end="", flush=True)
        if abs(now - angle) > MAX_ERROR:
            raise Stopped(f"the wrist is at {now:+.1f} degrees instead of {angle:+.1f}")
        if (heat := read("Present_Temperature")) > MAX_TEMPERATURE:
            raise Stopped(f"the motor is at {heat} C")

    before = {}
    touched = False
    try:
        if read("Torque_Enable"):
            raise Stopped("the motor is already switched on. Unplug the 12 V supply, plug it back in and try again")
        if read("Homing_Offset") != saved["homing_offset"]:
            raise Stopped("the motor's zero differs from the calibration file. Run: robot/arm zero-wrist follower")
        if read("Operating_Mode") != 0:
            raise Stopped("the motor is not in position mode")
        find_start()

        print(f"The wrist will turn {SWING} degrees each way, slowly. The other motors stay off, so rest the arm on "
              "the table.\nKeep fingers and cables clear, and one hand on the 12 V switch. Ctrl+C also stops it.")
        input("Press Enter to start, or Ctrl+C to cancel: ")
        before = {name: read(name) for name in LIMITS}
        start = find_start()  # again, as it may have been turned in the meantime
        touched = True
        for name, value in LIMITS.items():
            write(name, value)
        write("Goal_Position", start)  # so that it does not jump to an old goal when switched on
        bus.enable_torque(JOINT, num_retry=2)

        angle, step = 0.0, SPEED / RATE_HZ
        for _ in range(RATE_HZ):
            go(angle)
        for target in (SWING, 0, -SWING, 0):
            while angle != target:
                angle += step if target > angle else -step
                go(angle)
            for _ in range(RATE_HZ // 2):
                go(angle)
        print("\nPassed: the wrist followed all the way.")
        return 0
    except KeyboardInterrupt:
        print("\nStopped by hand.")
        return 1
    except (Stopped, ConnectionError, RuntimeError) as error:
        print(f"\nStopped: {error}.", file=sys.stderr)
        return 1
    finally:
        if touched:
            try:
                bus.disable_torque(JOINT, num_retry=5)
                print("The wrist motor is off.")
            except (ConnectionError, RuntimeError):
                print("COULD NOT SWITCH THE MOTOR OFF. Switch off the 12 V supply now.", file=sys.stderr)
            else:
                try:
                    for name, value in before.items():
                        write(name, value)
                except (ConnectionError, RuntimeError):
                    print("Its force and speed limits stay low until the 12 V supply is switched off and on.")
        bus.disconnect(disable_torque=False)


if __name__ == "__main__":
    sys.exit(main())
