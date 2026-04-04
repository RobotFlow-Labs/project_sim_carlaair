"""W5 Gym-style RL environment over the shared tick loop."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np

from anima_sim_carlaair.core.coords import carla_pose_to_ned


@dataclass(slots=True)
class RLEnvConfig:
    max_steps: int = 32
    step_scale: float = 0.5
    tolerance_m: float = 0.5
    ground_pose_cm: tuple[float, ...] = (0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0)
    drone_pose_ned_m: tuple[float, ...] = (4.0, -3.0, -10.0, 1.0, 0.0, 0.0, 0.0)


class CarlaAirRLEnv:
    def __init__(self, world_bridge, config: RLEnvConfig | None = None) -> None:
        self.world_bridge = world_bridge
        self.config = config or RLEnvConfig()
        self._rng = np.random.default_rng(0)
        self._step_count = 0
        self._ground_pose_cm = np.asarray(self.config.ground_pose_cm, dtype=np.float32)
        self._drone_pose_ned_m = np.asarray(self.config.drone_pose_ned_m, dtype=np.float32)

    def _make_observation(self) -> np.ndarray:
        target_pose_ned = carla_pose_to_ned(self._ground_pose_cm)
        error = target_pose_ned[:3] - self._drone_pose_ned_m[:3]
        return np.concatenate(
            [target_pose_ned[:3], self._drone_pose_ned_m[:3], error], dtype=np.float32
        )

    def reset(self, *, seed: int | None = None, options: dict[str, Any] | None = None):
        if seed is not None:
            self._rng = np.random.default_rng(seed)
        self._step_count = 0
        self._ground_pose_cm = np.asarray(self.config.ground_pose_cm, dtype=np.float32)
        self._drone_pose_ned_m = np.asarray(self.config.drone_pose_ned_m, dtype=np.float32).copy()
        if options and "drone_offset_xy" in options:
            offset = np.asarray(options["drone_offset_xy"], dtype=np.float32)
            self._drone_pose_ned_m[:2] += offset
        observation = self._make_observation()
        info = {"workflow": "W5", "step_count": self._step_count}
        return observation, info

    def step(self, action: np.ndarray | list[float] | tuple[float, ...]):
        action_vector = np.asarray(action, dtype=np.float32)
        if action_vector.shape != (3,):
            raise ValueError("Action must have shape (3,)")
        self._step_count += 1
        self._drone_pose_ned_m[:3] += np.clip(action_vector, -1.0, 1.0) * self.config.step_scale
        tick = self.world_bridge.step_sync(
            tick_id=self._step_count,
            weather_id="rl_env",
            ground_pose_cm=self._ground_pose_cm,
            aerial_pose_ned_m=self._drone_pose_ned_m,
        )
        observation = self._make_observation()
        target_pose_ned = carla_pose_to_ned(self._ground_pose_cm)
        distance = float(np.linalg.norm(target_pose_ned[:3] - self._drone_pose_ned_m[:3]))
        reward = -distance
        terminated = distance <= self.config.tolerance_m
        truncated = self._step_count >= self.config.max_steps
        info = {"tick_id": tick.tick_id, "distance_to_target_m": distance}
        return observation, reward, terminated, truncated, info
