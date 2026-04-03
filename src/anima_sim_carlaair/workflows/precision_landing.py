"""W1 precision landing runner."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np

from anima_sim_carlaair.core.coords import carla_pose_to_ned


@dataclass(slots=True)
class PrecisionLandingConfig:
    tolerance_m: float = 0.5
    max_steps: int = 25
    horizontal_gain: float = 0.5
    descent_step_m: float = 0.75
    ground_pose_cm: tuple[float, ...] = (0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0)
    drone_pose_ned_m: tuple[float, ...] = (4.0, -3.0, -12.0, 1.0, 0.0, 0.0, 0.0)


def _to_config(config: PrecisionLandingConfig | dict[str, Any]) -> PrecisionLandingConfig:
    if isinstance(config, PrecisionLandingConfig):
        return config
    return PrecisionLandingConfig(**config)


def run(world_bridge, cfg: PrecisionLandingConfig | dict[str, Any]) -> dict[str, Any]:
    """Approximate the paper loop structure for landing metrics."""

    config = _to_config(cfg)
    target_pose_ned = carla_pose_to_ned(np.asarray(config.ground_pose_cm, dtype=np.float32))
    drone_pose = np.asarray(config.drone_pose_ned_m, dtype=np.float32).copy()

    step_count = 0
    while step_count < config.max_steps:
        error_xy = target_pose_ned[:2] - drone_pose[:2]
        horizontal_error = float(np.linalg.norm(error_xy))
        if horizontal_error <= config.tolerance_m:
            break
        drone_pose[:2] += error_xy * config.horizontal_gain
        drone_pose[2] = min(drone_pose[2] + config.descent_step_m, -config.tolerance_m)
        step_count += 1
        world_bridge.step_sync(
            tick_id=step_count,
            ground_pose_cm=np.asarray(config.ground_pose_cm, dtype=np.float32),
            aerial_pose_ned_m=drone_pose,
            weather_id="precision_landing",
        )

    final_horizontal_error = float(np.linalg.norm(target_pose_ned[:2] - drone_pose[:2]))
    return {
        "workflow": "W1",
        "steps": step_count,
        "final_horizontal_error_m": final_horizontal_error,
        "target_pose_ned_m": target_pose_ned.tolist(),
        "drone_pose_ned_m": drone_pose.tolist(),
        "within_tolerance": final_horizontal_error <= config.tolerance_m,
    }
