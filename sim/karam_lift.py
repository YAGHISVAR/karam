"""Our cube lifting task: Isaac Lab's Isaac-Lift-SO101-MDP2, but the actor cannot feel touch.

The real SO-101 has no touch sensors, so the actor (which runs on the real arm) must not use touch force.
The critic is only used in training, so it keeps it.
"""

from isaaclab.utils import configclass, replace
from isaaclab_tasks_experimental.mdp2.lift.config.so101.agents.rsl_rl_ppo_cfg import SO101LiftPPORunnerCfg
from isaaclab_tasks_experimental.mdp2.lift.config.so101.so101_env_cfg import TASK, SO101LiftEnvCfg

# Take "contact" (touch force) out of what the robot senses, and put it in a group of its own.
proprio = dict(TASK.observations["proprio"])
privileged = {"contact": proprio.pop("contact")}


@configclass
class KaramLiftEnvCfg(SO101LiftEnvCfg):
    task = replace(TASK, observations={**TASK.observations, "proprio": proprio, "privileged": privileged})


@configclass
class KaramLiftPPOCfg(SO101LiftPPORunnerCfg):
    experiment_name = "karam_lift"
    save_interval = 50  # the original saves every 250 rounds
    obs_groups = {
        "actor": ["policy", "proprio"],
        "critic": ["policy", "proprio", "privileged"],
    }
