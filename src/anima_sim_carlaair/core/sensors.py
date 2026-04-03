"""Typed sensor contracts for shared air-ground simulator ticks."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import numpy as np


def _coerce_array(data: Any, *, ndim: int | None = None, last_dim: int | None = None) -> np.ndarray:
    array = np.asarray(data)
    if ndim is not None and array.ndim != ndim:
        raise ValueError(f"Expected {ndim} dimensions, got {array.ndim}")
    if last_dim is not None and array.shape[-1] != last_dim:
        raise ValueError(f"Expected trailing dimension {last_dim}, got {array.shape[-1]}")
    return array


@dataclass(frozen=True, slots=True)
class ImagePacket:
    frame: np.ndarray
    frame_id: str

    def __post_init__(self) -> None:
        frame = _coerce_array(self.frame, ndim=3, last_dim=3)
        object.__setattr__(self, "frame", frame)


@dataclass(frozen=True, slots=True)
class DepthPacket:
    frame: np.ndarray
    frame_id: str

    def __post_init__(self) -> None:
        frame = _coerce_array(self.frame, ndim=2).astype(np.float32)
        object.__setattr__(self, "frame", frame)


@dataclass(frozen=True, slots=True)
class SemanticPacket:
    frame: np.ndarray
    frame_id: str

    def __post_init__(self) -> None:
        frame = _coerce_array(self.frame, ndim=2).astype(np.uint8)
        object.__setattr__(self, "frame", frame)


@dataclass(frozen=True, slots=True)
class PointCloudPacket:
    points: np.ndarray
    frame_id: str

    def __post_init__(self) -> None:
        points = _coerce_array(self.points, ndim=2, last_dim=4).astype(np.float32)
        object.__setattr__(self, "points", points)


@dataclass(frozen=True, slots=True)
class RadarPacket(PointCloudPacket):
    """Radar points share the same Nx4 contract in the current wrapper."""


@dataclass(frozen=True, slots=True)
class ImuPacket:
    linear_acceleration_xyz: np.ndarray
    angular_velocity_xyz: np.ndarray
    frame_id: str

    def __post_init__(self) -> None:
        object.__setattr__(
            self,
            "linear_acceleration_xyz",
            _coerce_array(self.linear_acceleration_xyz, ndim=1).astype(np.float32),
        )
        object.__setattr__(
            self,
            "angular_velocity_xyz",
            _coerce_array(self.angular_velocity_xyz, ndim=1).astype(np.float32),
        )


@dataclass(frozen=True, slots=True)
class GnssPacket:
    latitude: float
    longitude: float
    altitude_m: float
    frame_id: str


@dataclass(frozen=True, slots=True)
class BarometerPacket:
    altitude_m: float
    pressure_pa: float
    frame_id: str


@dataclass(frozen=True, slots=True)
class WorkflowMetadata:
    workflow_id: str
    notes: dict[str, Any] = field(default_factory=dict)


SensorPacket = (
    ImagePacket
    | DepthPacket
    | SemanticPacket
    | PointCloudPacket
    | RadarPacket
    | ImuPacket
    | GnssPacket
    | BarometerPacket
    | WorkflowMetadata
)


@dataclass(frozen=True, slots=True)
class JointTickState:
    tick_id: int
    world_time_s: float
    weather_id: str
    ground_pose_cm: np.ndarray
    aerial_pose_ned_m: np.ndarray
    sensor_packets: dict[str, SensorPacket]

    def __post_init__(self) -> None:
        object.__setattr__(
            self,
            "ground_pose_cm",
            _coerce_array(self.ground_pose_cm, ndim=1).astype(np.float32),
        )
        object.__setattr__(
            self,
            "aerial_pose_ned_m",
            _coerce_array(self.aerial_pose_ned_m, ndim=1).astype(np.float32),
        )
        if self.ground_pose_cm.shape != (7,):
            raise ValueError("ground_pose_cm must have shape (7,)")
        if self.aerial_pose_ned_m.shape != (7,):
            raise ValueError("aerial_pose_ned_m must have shape (7,)")

    def to_dict(self) -> dict[str, Any]:
        return {
            "tick_id": self.tick_id,
            "world_time_s": self.world_time_s,
            "weather_id": self.weather_id,
            "ground_pose_cm": self.ground_pose_cm,
            "aerial_pose_ned_m": self.aerial_pose_ned_m,
            "sensor_packets": self.sensor_packets,
        }
