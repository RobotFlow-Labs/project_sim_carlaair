from __future__ import annotations

import numpy as np

from anima_sim_carlaair.core.world_bridge import JointWorldBridge


class DummyClient:
    def __init__(self) -> None:
        self.ticks = 0

    def tick(self) -> None:
        self.ticks += 1


def test_bridge_returns_tick_dict():
    bridge = JointWorldBridge(DummyClient(), DummyClient())
    tick = bridge.step_sync()
    assert tick.tick_id == 1
    assert tick.to_dict()["tick_id"] == 1


def test_bridge_owns_both_clients():
    ground = DummyClient()
    aerial = DummyClient()
    bridge = JointWorldBridge(ground, aerial)
    bridge.step_sync()
    assert bridge.ground_client is ground
    assert bridge.aerial_client is aerial
    assert ground.ticks == 1
    assert aerial.ticks == 1


def test_bridge_can_be_seeded_with_explicit_ground_pose():
    bridge = JointWorldBridge(DummyClient(), DummyClient())
    ground_pose = np.array([500.0, 0.0, 200.0, 1.0, 0.0, 0.0, 0.0], dtype=np.float32)
    tick = bridge.step_sync(ground_pose_cm=ground_pose)
    assert tick.ground_pose_cm.shape == (7,)
    assert tick.aerial_pose_ned_m.shape == (7,)
