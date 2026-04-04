from __future__ import annotations

import numpy as np

from anima_sim_carlaair.core.sensors import (
    BarometerPacket,
    DepthPacket,
    GnssPacket,
    ImagePacket,
    ImuPacket,
    JointTickState,
    PointCloudPacket,
    SemanticPacket,
    WorkflowMetadata,
)


def test_joint_tick_state_has_packets():
    packets = {
        "rgb": ImagePacket(frame=np.zeros((8, 8, 3), dtype=np.uint8), frame_id="rgb"),
        "depth": DepthPacket(frame=np.zeros((8, 8), dtype=np.float32), frame_id="depth"),
        "semantic": SemanticPacket(frame=np.zeros((8, 8), dtype=np.uint8), frame_id="semantic"),
        "lidar": PointCloudPacket(points=np.zeros((4, 4), dtype=np.float32), frame_id="lidar"),
        "imu": ImuPacket(
            linear_acceleration_xyz=np.zeros(3, dtype=np.float32),
            angular_velocity_xyz=np.zeros(3, dtype=np.float32),
            frame_id="imu",
        ),
        "gnss": GnssPacket(latitude=0.0, longitude=0.0, altitude_m=0.0, frame_id="gnss"),
        "barometer": BarometerPacket(altitude_m=0.0, pressure_pa=101325.0, frame_id="barometer"),
        "workflow": WorkflowMetadata(workflow_id="W1"),
    }
    tick = JointTickState(
        tick_id=1,
        world_time_s=0.1,
        weather_id="ClearNoon",
        ground_pose_cm=np.array([0, 0, 0, 1, 0, 0, 0], dtype=np.float32),
        aerial_pose_ned_m=np.array([0, 0, 0, 1, 0, 0, 0], dtype=np.float32),
        sensor_packets=packets,
    )
    assert "sensor_packets" in tick.to_dict()
    assert set(tick.sensor_packets) >= {
        "rgb",
        "depth",
        "semantic",
        "lidar",
        "imu",
        "gnss",
        "barometer",
    }
