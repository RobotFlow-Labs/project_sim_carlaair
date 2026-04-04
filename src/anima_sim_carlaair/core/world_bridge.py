"""Shared-tick bridge over CARLA and AirSim clients."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Protocol

import numpy as np

from .coords import carla_pose_to_ned
from .sensors import JointTickState, SensorPacket


class TickClient(Protocol):
    def tick(self) -> Any: ...


@dataclass(frozen=True, slots=True)
class ClientSnapshot:
    name: str
    connected: bool


class JointWorldBridge:
    """Own both native clients and expose one mockable shared tick contract."""

    def __init__(
        self,
        ground_client: Any,
        aerial_client: Any,
        *,
        origin_cm: np.ndarray | list[float] | tuple[float, float, float] | None = None,
    ) -> None:
        self.ground_client = ground_client
        self.aerial_client = aerial_client
        self.origin_cm = (
            np.zeros(3, dtype=np.float32)
            if origin_cm is None
            else np.asarray(origin_cm, dtype=np.float32)
        )
        if self.origin_cm.shape != (3,):
            raise ValueError("origin_cm must have shape (3,)")
        self._tick_id = 0

    def describe_clients(self) -> tuple[ClientSnapshot, ClientSnapshot]:
        return (
            ClientSnapshot(
                name=type(self.ground_client).__name__, connected=self.ground_client is not None
            ),
            ClientSnapshot(
                name=type(self.aerial_client).__name__, connected=self.aerial_client is not None
            ),
        )

    def next_tick_id(self) -> int:
        self._tick_id += 1
        return self._tick_id

    def step_sync(
        self,
        *,
        world_time_s: float = 0.0,
        weather_id: str = "unknown",
        ground_pose_cm: np.ndarray | list[float] | tuple[float, ...] | None = None,
        aerial_pose_ned_m: np.ndarray | list[float] | tuple[float, ...] | None = None,
        sensor_packets: dict[str, SensorPacket] | None = None,
        tick_id: int | None = None,
    ) -> JointTickState:
        self._tick_ground_if_supported()
        self._tick_aerial_if_supported()

        current_ground_pose = (
            np.asarray(ground_pose_cm, dtype=np.float32)
            if ground_pose_cm is not None
            else np.array([0, 0, 0, 1, 0, 0, 0], dtype=np.float32)
        )
        if current_ground_pose.shape != (7,):
            raise ValueError("ground_pose_cm must have shape (7,)")

        current_aerial_pose = (
            np.asarray(aerial_pose_ned_m, dtype=np.float32)
            if aerial_pose_ned_m is not None
            else carla_pose_to_ned(current_ground_pose, origin_cm=self.origin_cm)
        )
        if current_aerial_pose.shape != (7,):
            raise ValueError("aerial_pose_ned_m must have shape (7,)")

        return JointTickState(
            tick_id=tick_id if tick_id is not None else self.next_tick_id(),
            world_time_s=world_time_s,
            weather_id=weather_id,
            ground_pose_cm=current_ground_pose,
            aerial_pose_ned_m=current_aerial_pose,
            sensor_packets=sensor_packets or {},
        )

    def _tick_ground_if_supported(self) -> None:
        tick = getattr(self.ground_client, "tick", None)
        if callable(tick):
            tick()

    def _tick_aerial_if_supported(self) -> None:
        tick = getattr(self.aerial_client, "tick", None)
        if callable(tick):
            tick()
