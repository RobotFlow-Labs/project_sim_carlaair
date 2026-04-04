from __future__ import annotations

import numpy as np

from anima_sim_carlaair.core.coords import carla_pose_to_ned
from anima_sim_carlaair.core.sensors import ImagePacket
from anima_sim_carlaair.core.world_bridge import JointWorldBridge


class SilentClient:
    def tick(self) -> None:
        return None


def test_joint_tick_contains_ground_and_aerial_pose():
    bridge = JointWorldBridge(SilentClient(), SilentClient())
    ground_pose = np.array([100.0, 200.0, 300.0, 1.0, 0.0, 0.0, 0.0], dtype=np.float32)
    tick = bridge.step_sync(
        ground_pose_cm=ground_pose,
        aerial_pose_ned_m=carla_pose_to_ned(ground_pose),
        sensor_packets={
            "rgb": ImagePacket(frame=np.zeros((4, 4, 3), dtype=np.uint8), frame_id="rgb")
        },
    )
    assert tick.ground_pose_cm.shape == (7,)
    assert tick.aerial_pose_ned_m.shape == (7,)
    assert "rgb" in tick.sensor_packets
