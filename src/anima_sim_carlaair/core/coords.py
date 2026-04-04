"""Coordinate and pose transforms between CARLA and AirSim NED frames."""

from __future__ import annotations

import numpy as np


def _as_vector(
    values: np.ndarray | list[float] | tuple[float, ...], *, expected_size: int
) -> np.ndarray:
    vector = np.asarray(values, dtype=np.float32)
    if vector.shape != (expected_size,):
        raise ValueError(f"Expected vector of shape ({expected_size},), got {vector.shape}")
    return vector


def carla_xyz_cm_to_ned_m(
    xyz_cm: np.ndarray | list[float] | tuple[float, float, float],
    origin_cm: np.ndarray | list[float] | tuple[float, float, float] | None = None,
) -> np.ndarray:
    """Convert CARLA centimeters in z-up to AirSim NED meters."""

    xyz = _as_vector(xyz_cm, expected_size=3)
    origin = (
        np.zeros(3, dtype=np.float32)
        if origin_cm is None
        else _as_vector(origin_cm, expected_size=3)
    )
    delta_cm = xyz - origin
    return np.array([delta_cm[0], delta_cm[1], -delta_cm[2]], dtype=np.float32) / 100.0


def ned_m_to_carla_xyz_cm(
    xyz_ned_m: np.ndarray | list[float] | tuple[float, float, float],
    origin_cm: np.ndarray | list[float] | tuple[float, float, float] | None = None,
) -> np.ndarray:
    """Invert the CARLA z-up to AirSim NED conversion."""

    xyz = _as_vector(xyz_ned_m, expected_size=3) * 100.0
    origin = (
        np.zeros(3, dtype=np.float32)
        if origin_cm is None
        else _as_vector(origin_cm, expected_size=3)
    )
    delta_cm = np.array([xyz[0], xyz[1], -xyz[2]], dtype=np.float32)
    return origin + delta_cm


def normalize_quaternion(
    quaternion_wxyz: np.ndarray | list[float] | tuple[float, float, float, float],
) -> np.ndarray:
    """Return a unit quaternion in `(w, x, y, z)` ordering."""

    quaternion = _as_vector(quaternion_wxyz, expected_size=4)
    norm = np.linalg.norm(quaternion)
    if norm == 0:
        raise ValueError("Quaternion norm cannot be zero.")
    return quaternion / norm


def carla_pose_to_ned(
    pose_wxyz_cm: np.ndarray | list[float] | tuple[float, ...],
    origin_cm: np.ndarray | list[float] | tuple[float, float, float] | None = None,
) -> np.ndarray:
    """Convert a CARLA pose `[x_cm, y_cm, z_cm, qw, qx, qy, qz]` to AirSim NED meters."""

    pose = _as_vector(pose_wxyz_cm, expected_size=7)
    position_ned = carla_xyz_cm_to_ned_m(pose[:3], origin_cm=origin_cm)
    orientation = normalize_quaternion(pose[3:])
    return np.concatenate([position_ned, orientation], dtype=np.float32)


def ned_pose_to_carla(
    pose_wxyz_ned_m: np.ndarray | list[float] | tuple[float, ...],
    origin_cm: np.ndarray | list[float] | tuple[float, float, float] | None = None,
) -> np.ndarray:
    """Convert an AirSim NED pose back into CARLA centimeters."""

    pose = _as_vector(pose_wxyz_ned_m, expected_size=7)
    position_cm = ned_m_to_carla_xyz_cm(pose[:3], origin_cm=origin_cm)
    orientation = normalize_quaternion(pose[3:])
    return np.concatenate([position_cm, orientation], dtype=np.float32)


def spawn_offset_cm_to_ned_m(
    offset_cm: np.ndarray | list[float] | tuple[float, float, float],
) -> np.ndarray:
    """Expose the map-specific spawn offset helper used by replay tooling."""

    return carla_xyz_cm_to_ned_m(offset_cm, origin_cm=np.zeros(3, dtype=np.float32))
