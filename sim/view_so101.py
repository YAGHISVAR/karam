"""Show the SO-101 in Isaac Lab and sweep its joints one at a time. Simulation only.

Run sim/get_so101.py once first, then:
env -u PYTHONPATH venvs/isaaclab/bin/python sim/view_so101.py
"""

import argparse
import math
from pathlib import Path

from isaaclab.app import add_launcher_args, launch_simulation

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--physics", default="newton_mjwarp", help="Physics backend.")
parser.add_argument("--max_steps", type=int, default=-1, help="Stop after this many steps; negative runs forever.")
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
SWEEP_SECONDS = 4.0  # time spent on each joint


@configclass
class SceneCfg(InteractiveSceneCfg):
    ground = AssetBaseCfg(prim_path="/World/Ground", spawn=sim_utils.GroundPlaneCfg())
    light = AssetBaseCfg(prim_path="/World/Light", spawn=sim_utils.DomeLightCfg(intensity=2500.0))
    robot: ArticulationCfg = replace(SO101_CFG, prim_path="{ENV_REGEX_NS}/Robot")
    robot.spawn.usd_path = str(USD)


def main() -> None:
    if not USD.exists():
        raise SystemExit("SO-101 model not found. Run sim/get_so101.py first.")
    sim_cfg = sim_utils.SimulationCfg(dt=0.005)
    with launch_simulation(sim_cfg, args):
        sim = sim_utils.SimulationContext(sim_cfg)
        sim.set_camera_view(eye=(0.6, -0.6, 0.45), target=(0.1, 0.0, 0.12))
        scene = instantiate(SceneCfg(num_envs=1, env_spacing=2.0))
        sim.reset()
        robot = scene["robot"]
        limits = robot.data.joint_pos_limits.torch[0]
        soft = robot.data.soft_joint_pos_limits.torch
        for name, (low, high) in zip(robot.joint_names, limits.tolist()):
            print(f"{name:14} {math.degrees(low):7.1f} to {math.degrees(high):6.1f} deg")

        home = robot.data.default_joint_pos.torch.clone()
        robot.write_joint_position_to_sim_index(position=home)
        step = 0
        worst = torch.zeros(robot.num_joints, device=robot.device)
        while sim.is_running() and (args.max_steps < 0 or step < args.max_steps):
            time = step * sim_cfg.dt
            joint = int(time / SWEEP_SECONDS) % robot.num_joints
            target = home.clone()
            target[:, joint] += 0.5 * math.sin(2 * math.pi * time / SWEEP_SECONDS)
            target = target.clamp(soft[..., 0], soft[..., 1])
            robot.actuators.target_command.set_position_index(value=target)
            scene.write_data_to_sim()
            sim.step()
            scene.update(sim_cfg.dt)
            worst = torch.maximum(worst, (robot.data.joint_pos.torch - target).abs()[0])
            step += 1
        print("Largest tracking error (deg):", [round(math.degrees(e), 1) for e in worst.tolist()])


if __name__ == "__main__":
    main()
