"""LeRobot's teleoperation with a guard on the follower's wrist_roll.

The leader's reading flips from +180 to -180 degrees when its wrist passes half a turn. Unguarded, the
follower would swing almost all the way round. The guard holds the follower's wrist still instead.
Takes the options of lerobot-teleoperate (normally run through: robot/arm teleop).
"""

from lerobot.robots.so_follower import SO101Follower
from lerobot.scripts import lerobot_teleoperate

from wrist import HIGH, JOINT, LOW

STOP_GAP = 10.0  # degrees to stay away from the end stops; a zero set by hand is good to about 5
FLIP = 90.0  # degrees between leader and follower that count as a flip
RESUME = 15.0  # degrees within which the follower starts to follow, at the start and after a flip
MAX_STEP = 3.0  # degrees per command; 180 degrees a second at 60 Hz
FORCE = 500  # of 1000


class WristGuard:
    """Turns the leader's wrist angle into a safe one for the follower."""

    def __init__(self, follower_angle: float):
        self.sent = follower_angle
        self.following = False

    def __call__(self, leader_angle: float) -> float:
        goal = min(max(leader_angle, LOW + STOP_GAP), HIGH - STOP_GAP)
        gap = abs(goal - self.sent)
        if self.following and gap > FLIP:
            self.following = False
            print(f"\nWrist held: the leader's wrist jumped to {leader_angle:.0f} degrees. "
                  f"Turn it back to about {self.sent:.0f}.")
        elif not self.following and gap <= RESUME:
            self.following = True
            print("\nWrist following.")
        if self.following:
            self.sent += min(max(goal - self.sent, -MAX_STEP), MAX_STEP)
        return self.sent


class GuardedFollower(SO101Follower):
    guard = None

    def configure(self) -> None:
        # The motors switch on at the end of this step. Aim them at where they are, not at an old goal.
        self.bus.disable_torque(num_retry=3)
        here = self.bus.sync_read("Present_Position", normalize=False, num_retry=3)
        for name, position in here.items():
            self.bus.write("Goal_Position", name, position, normalize=False, num_retry=3)
        self.bus.write("Torque_Limit", JOINT, FORCE, num_retry=3)
        super().configure()

    def send_action(self, action):
        key = f"{JOINT}.pos"
        if self.guard is None:
            self.guard = WristGuard(self.bus.sync_read("Present_Position", num_retry=3)[JOINT])
            if abs(action[key] - self.guard.sent) > RESUME:
                print(f"\nWrist held: turn the leader's wrist to about {self.guard.sent:.0f} degrees "
                      f"(it is at {action[key]:.0f}).")
        return super().send_action({**action, key: self.guard(action[key])})


def main() -> None:
    # Teleoperation creates the follower through this function. Stop if a LeRobot update renames it.
    if not hasattr(lerobot_teleoperate, "make_robot_from_config"):
        raise SystemExit("Error: the wrist guard no longer fits this LeRobot version. Teleoperation was not started.")
    lerobot_teleoperate.make_robot_from_config = GuardedFollower
    lerobot_teleoperate.main()


if __name__ == "__main__":
    main()
