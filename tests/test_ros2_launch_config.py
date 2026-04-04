"""Tests for ROS2 launch config and bridge — PRD-06."""

from __future__ import annotations

import numpy as np
import pytest

from anima_sim_carlaair.core.sensors import JointTickState
from anima_sim_carlaair.ros2.bridge import BridgeConfig, CarlaAirBridge, OfflinePublisher
from anima_sim_carlaair.ros2.topic_map import PAPER_TOPIC_COUNT


@pytest.fixture()
def bridge():
    config = BridgeConfig(offline=True)
    return CarlaAirBridge(config)


@pytest.fixture()
def sample_tick():
    return JointTickState(
        tick_id=1,
        world_time_s=0.05,
        weather_id="ClearNoon",
        ground_pose_cm=np.array([100, 200, 300, 1, 0, 0, 0], dtype=np.float32),
        aerial_pose_ned_m=np.array([1, 2, -3, 1, 0, 0, 0], dtype=np.float32),
        sensor_packets={},
    )


class TestBridgeConfig:
    def test_default_backends(self):
        cfg = BridgeConfig()
        assert len(cfg.enabled_backends) == 4

    def test_default_rate(self):
        cfg = BridgeConfig()
        assert cfg.publish_rate_hz == 20.0

    def test_default_offline(self):
        cfg = BridgeConfig()
        assert cfg.offline is True


class TestCarlaAirBridge:
    def test_topic_count_matches_paper(self, bridge):
        assert bridge.topic_count == PAPER_TOPIC_COUNT

    def test_topics_are_sorted(self, bridge):
        topics = bridge.topics
        assert topics == sorted(topics)

    def test_all_publishers_are_offline(self, bridge):
        for pub in bridge._publishers.values():
            assert isinstance(pub, OfflinePublisher)

    def test_publish_tick(self, bridge, sample_tick):
        count = bridge.publish_tick(sample_tick)
        assert count >= 5  # joint_tick, joint_state, ground, aerial, weather

    def test_publish_tick_increments_counter(self, bridge, sample_tick):
        bridge.publish_tick(sample_tick)
        bridge.publish_tick(sample_tick)
        stats = bridge.get_stats()
        assert stats["tick_count"] == 2

    def test_publish_workflow_result(self, bridge):
        success = bridge.publish_workflow_result("w1", "landing_error", 0.3)
        assert success is True

    def test_publish_unknown_topic_returns_false(self, bridge):
        success = bridge.publish_workflow_result("w99", "unknown", 0)
        assert success is False

    def test_get_stats(self, bridge):
        stats = bridge.get_stats()
        assert stats["topic_count"] == PAPER_TOPIC_COUNT
        assert stats["offline"] is True
        assert len(stats["backends_active"]) == 4


class TestLaunchConfig:
    def test_launch_config_importable(self, project_root):
        import importlib.util

        spec = importlib.util.spec_from_file_location(
            "sim_carlaair_launch", project_root / "launch" / "sim_carlaair.launch.py"
        )
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        assert mod.LAUNCH_CONFIG["node_name"] == "carlaair_bridge"
        assert mod.LAUNCH_CONFIG["publish_rate_hz"] == 20.0
        assert mod.LAUNCH_CONFIG["carla_rpc_port"] == 2000

    def test_launch_config_has_all_backends(self, project_root):
        import importlib.util

        spec = importlib.util.spec_from_file_location(
            "sim_carlaair_launch", project_root / "launch" / "sim_carlaair.launch.py"
        )
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        assert len(mod.LAUNCH_CONFIG["enabled_backends"]) == 4


class TestPartialBackendBridge:
    def test_single_backend(self):
        config = BridgeConfig(offline=True, enabled_backends=["joint_sync"])
        bridge = CarlaAirBridge(config)
        assert bridge.topic_count == 8  # joint_sync has 8 topics

    def test_no_backends(self):
        config = BridgeConfig(offline=True, enabled_backends=[])
        bridge = CarlaAirBridge(config)
        assert bridge.topic_count == 0
