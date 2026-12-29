"""Make the simulated SO-101 copy joint positions read from standard input.

Checks that the model's joint directions and zero positions match the real arm. Data only comes
in: nothing is sent to the arm. Normally run through: robot/arm mirror
"""

import argparse
import json
import math
import sys
import threading
from pathlib import Path

from isaaclab.app import add_launcher_args, launch_simulation

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--physics", default="newton_mjwarp", help="Physics backend.")
add_launcher_args(parser)
parser.set_defaults(visualizer=["newton"])
args = parser.parse_args()

import torch

import isaaclab.sim as sim_utils
from isaaclab.assets import ArticulationCfg, AssetBaseCfg
from isaaclab.scene import InteractiveSceneCfg
from isaaclab.utils import configclass, instantiate, replace
from isaaclab_assets.robots.so101 import SO101_CFG

USD = Path(__file__).resolve().parent.parent / "models/so101/usd/so101_new_calib.usda"
PRINT_SECONDS = 1.0


@configclass
class SceneCfg(InteractiveSceneCfg):
    ground = AssetBaseCfg(prim_path="/World/Ground", spawn=sim_utils.GroundPlaneCfg())
    light = AssetBaseCfg(prim_path="/World/Light", spawn=sim_utils.DomeLightCfg(intensity=2500.0))
    robot: ArticulationCfg = replace(SO101_CFG, prim_path="{ENV_REGEX_NS}/Robot")
    robot.spawn.usd_path = str(USD)


class JointReader(threading.Thread):
    """Keeps the newest reading, so a slow window never shows old positions."""

    def __init__(self) -> None:
        super().__init__(daemon=True)
        self.latest: dict[str, float] | None = None
        self.ended = False

    def run(self) -> None:
        for line in sys.stdin:
            self.latest = json.loads(line)
        self.ended = True


def model_degrees(reading: dict[str, float], names: list[str], limits: list[list[float]]) -> list[float]:
    """Convert a reading to model joint angles. The gripper's 0-100 % spans its model limits."""
    degrees = []
    for name, (low, high) in zip(names, limits):
        value = reading[name]
        degrees.append(low + value / 100 * (high - low) if name == "gripper" else value)
    return degrees


def main() -> None:
    if not USD.exists():
        raise SystemExit("SO-101 model not found. Run sim/get_so101.py first.")
    reader = JointReader()
    reader.start()
    sim_cfg = sim_utils.SimulationCfg(dt=1 / 60, gravity=(0.0, 0.0, 0.0))
    with launch_simulation(sim_cfg, args):
        sim = sim_utils.SimulationContext(sim_cfg)
        sim.set_camera_view(eye=(0.6, -0.6, 0.45), target=(0.1, 0.0, 0.12))
        scene = instantiate(SceneCfg(num_envs=1, env_spacing=2.0))
        sim.reset()
        robot = scene["robot"]
        names = robot.joint_names
        limits = [[math.degrees(v) for v in pair] for pair in robot.data.joint_pos_limits.torch[0].tolist()]
        still = torch.zeros(1, len(names), device=robot.device)
        print("\nMirroring. Move one joint of the real arm at a time; * is outside the model's limits.")
        print("  ".join(f"{name:>13}" for name in names))

        step = 0
        while sim.is_running() and not reader.ended:
            if reader.latest is not None:
                degrees = model_degrees(reader.latest, names, limits)
                inside = [min(max(d, low), high) for d, (low, high) in zip(degrees, limits)]
                position = torch.deg2rad(torch.tensor([inside], device=robot.device))
                robot.write_joint_position_to_sim_index(position=position)
                robot.write_joint_velocity_to_sim_index(velocity=still)
                robot.actuators.target_command.set_position_index(value=position)
                if step % round(PRINT_SECONDS / sim_cfg.dt) == 0:
                    print("  ".join(f"{d:12.1f}{' ' if d == i else '*'}" for d, i in zip(degrees, inside)), flush=True)
            scene.write_data_to_sim()
            sim.step()
            scene.update(sim_cfg.dt)
            step += 1
        if reader.latest is not None:
            shown = torch.rad2deg(robot.data.joint_pos.torch[0]).tolist()
            print("Last shown by the model:", {n: round(v, 1) for n, v in zip(names, shown)})
        if reader.ended:
            print("The arm stopped sending joint positions.")


if __name__ == "__main__":
    main()
