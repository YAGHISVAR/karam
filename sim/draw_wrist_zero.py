"""Draw docs/images/wrist_roll_zero.png: both SO-101 hands with wrist_roll at zero, from the URDFs.

Run: env -u PYTHONPATH venvs/isaaclab/bin/python sim/draw_wrist_zero.py
"""

import math
import xml.etree.ElementTree as ET
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import trimesh
import warp as wp
from trimesh.transformations import euler_matrix, rotation_matrix

ROOT = Path(__file__).resolve().parent.parent
URDF = ROOT / "models/so101/urdf"
ARMS = {"Follower": "so101_new_calib.urdf", "Leader": "so101_leader_new_calib.urdf"}
POSE = {"gripper": math.radians(25)}  # every other joint is at zero
HAND = {"gripper_link", "moving_jaw_so101_v1_link", "trigger_link"}
SIZE = 700


def origin(element) -> np.ndarray:
    o = element.find("origin")
    matrix = euler_matrix(*map(float, o.get("rpy").split()))
    matrix[:3, 3] = [float(v) for v in o.get("xyz").split()]
    return matrix


def load(file: str):
    """Return triangles and colours in the base frame, and the pose of every link."""
    robot = ET.parse(URDF / file).getroot()
    poses = {"base_link": np.eye(4)}
    joints = robot.findall("joint")
    while joints:
        joint = next(j for j in joints if j.find("parent").get("link") in poses)
        joints.remove(joint)
        turn = rotation_matrix(POSE.get(joint.get("name"), 0.0), [0, 0, 1])
        poses[joint.find("child").get("link")] = poses[joint.find("parent").get("link")] @ origin(joint) @ turn
    triangles, colours = [], []
    for link in robot.findall("link"):
        for visual in link.findall("visual"):
            mesh = trimesh.load(URDF / visual.find("geometry/mesh").get("filename"), force="mesh")
            mesh.apply_transform(poses[link.get("name")] @ origin(visual))
            triangles.append(mesh.triangles)
            motor = "sts3215" in visual.find("geometry/mesh").get("filename")
            colour = (0.2, 0.2, 0.22) if motor else (1.0, 0.65, 0.1) if link.get("name") in HAND else (0.72, 0.74, 0.78)
            colours.append(np.tile(colour, (len(mesh.triangles), 1)))
    return np.concatenate(triangles), np.concatenate(colours), poses


@wp.kernel
def cast(mesh: wp.uint64, origins: wp.array(dtype=wp.vec3), direction: wp.vec3, face: wp.array(dtype=int)):
    i = wp.tid()
    hit = wp.mesh_query_ray(mesh, origins[i], direction, 10.0)
    face[i] = hit.face if hit.result else -1


def picture(triangles, colours, target, look, up, width):
    look = look / np.linalg.norm(look)
    right = np.cross(look, up)
    right /= np.linalg.norm(right)
    up = np.cross(right, look)
    mesh = wp.Mesh(wp.array(triangles.reshape(-1, 3), dtype=wp.vec3), wp.array(np.arange(triangles.size // 3), dtype=int))
    axis = np.linspace(-width / 2, width / 2, SIZE)
    u, v = np.meshgrid(axis, -axis)
    origins = target - 1.0 * look + u[..., None] * right + v[..., None] * up
    face = wp.zeros(SIZE * SIZE, dtype=int)
    wp.launch(cast, SIZE * SIZE, [mesh.id, wp.array(origins.reshape(-1, 3), dtype=wp.vec3), wp.vec3(*look), face])
    face = face.numpy()
    normals = np.cross(triangles[:, 1] - triangles[:, 0], triangles[:, 2] - triangles[:, 0])
    normals /= np.linalg.norm(normals, axis=1, keepdims=True) + 1e-12
    light = -look + 0.5 * up + 0.4 * right
    shade = 0.35 + 0.65 * np.abs(normals @ (light / np.linalg.norm(light)))
    image = np.ones((SIZE * SIZE, 3))
    image[face >= 0] = (colours * shade[:, None])[face[face >= 0]]
    return image.reshape(SIZE, SIZE, 3)


def main() -> None:
    wp.init()
    figure, axes = plt.subplots(2, 3, figsize=(13.5, 9.4))
    for row, (arm, file) in zip(axes, ARMS.items()):
        triangles, colours, poses = load(file)
        hand = poses["gripper_link"]
        forward = -hand[:3, 2]  # the way the fingers point
        z = np.array([0.0, 0.0, 1.0])
        centre = hand[:3, 3] + 0.04 * forward
        print(arm, "fingers point to", forward.round(3), "jaw side", hand[:3, 0].round(3))
        views = {
            "Whole arm, from its right side": (np.array([0.2, 0, 0.14]), np.array([0.0, 1.0, 0.0]), z, 0.6),
            "Hand, seen from the front": (centre, -forward, z, 0.2),
            "Hand, seen from above": (centre, -z, forward, 0.24),
        }
        for ax, (title, view) in zip(row, views.items()):
            ax.imshow(np.clip(picture(triangles, colours, *view), 0, 1))
            ax.set_title(f"{arm}: {title}", fontsize=11)
            ax.axis("off")
    figure.tight_layout()
    path = ROOT / "docs/images/wrist_roll_zero.png"
    figure.savefig(path, dpi=80)
    print(path)


if __name__ == "__main__":
    main()
