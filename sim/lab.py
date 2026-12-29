"""Isaac Lab's own command line, plus our task Karam-Lift-SO101 and a fix for the experimental SO-101 tasks.

Isaac Lab 3.1.0 renamed isaaclab_physx to isaaclab_isaacsim, but those tasks still import the old name.
Use it like the isaaclab command:
env -u PYTHONPATH venvs/isaaclab/bin/python sim/lab.py random_agent --task Isaac-Lift-SO101-MDP2 --num_envs 4
"""

import importlib
import importlib.util
import sys

OLD, NEW = "isaaclab_physx", "isaaclab_isaacsim"


class RenamedModule:
    """Import OLD.x as NEW.x, so that both names give the very same module."""

    def find_spec(self, name, path=None, target=None):
        if name == OLD or name.startswith(OLD + "."):
            return importlib.util.spec_from_loader(name, self)
        return None

    def create_module(self, spec):
        module = importlib.import_module(NEW + spec.name[len(OLD) :])
        self.spec = module.__spec__
        return module

    def exec_module(self, module):
        module.__spec__ = self.spec  # importing under the old name replaced it


if __name__ == "__main__":
    if importlib.util.find_spec(OLD) is None:  # not needed once Isaac Lab fixes the name
        sys.meta_path.append(RenamedModule())
    import gymnasium as gym
    from isaaclab.cli import cli

    gym.register(
        id="Karam-Lift-SO101",
        entry_point="isaaclab_experimental.envs:MDP2RLEnv",
        disable_env_checker=True,
        kwargs={
            "env_cfg_entry_point": "karam_lift:KaramLiftEnvCfg",
            "rsl_rl_cfg_entry_point": "karam_lift:KaramLiftPPOCfg",
            "default_agent": "rsl_rl",
        },
    )

    cli()
