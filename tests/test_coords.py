from __future__ import annotations

import numpy as np

from anima_sim_carlaair.core.coords import (
    carla_pose_to_ned,
    carla_xyz_cm_to_ned_m,
    ned_pose_to_carla,
    spawn_offset_cm_to_ned_m,
)


def test_z_axis_is_flipped():
    xyz_ned = carla_xyz_cm_to_ned_m(np.array([100.0, 250.0, 300.0], dtype=np.float32))
    assert np.allclose(xyz_ned, np.array([1.0, 2.5, -3.0], dtype=np.float32))


def test_pose_round_trip_preserves_quaternion():
    pose = np.array([100.0, 200.0, 300.0, 1.0, 0.0, 0.0, 0.0], dtype=np.float32)
    converted = carla_pose_to_ned(pose)
    round_trip = ned_pose_to_carla(converted)
    assert np.allclose(round_trip, pose)


def test_spawn_offset_helper_uses_same_equation():
    offset = spawn_offset_cm_to_ned_m(np.array([17220.0, -18386.0, 2745.0], dtype=np.float32))
    assert np.allclose(offset, np.array([172.2, -183.86, -27.45], dtype=np.float32))
