from __future__ import annotations

import numpy as np

from anima_sim_carlaair.core.world_bridge import JointWorldBridge
from anima_sim_carlaair.workflows.rl_env import CarlaAirRLEnv


def test_rl_env_reset_returns_obs_and_info():
    env = CarlaAirRLEnv(JointWorldBridge(None, None))
    observation, info = env.reset(seed=7)
    assert isinstance(observation, np.ndarray)
    assert observation.ndim == 1
    assert info["workflow"] == "W5"


def test_rl_env_step_returns_gym_style_tuple():
    env = CarlaAirRLEnv(JointWorldBridge(None, None))
    env.reset(seed=7)
    observation, reward, terminated, truncated, info = env.step(
        np.array([0.0, 0.0, 1.0], dtype=np.float32)
    )
    assert isinstance(observation, np.ndarray)
    assert isinstance(reward, float)
    assert isinstance(terminated, bool)
    assert isinstance(truncated, bool)
    assert "distance_to_target_m" in info
