"""Tests for ROS2 topic contract — PRD-06."""

from __future__ import annotations


from anima_sim_carlaair.ros2.topic_map import (
    PAPER_BACKEND_COUNTS,
    PAPER_TOPIC_COUNT,
    TOPIC_MAP,
    TopicSpec,
    get_backend_counts,
    get_topic_count,
    get_topics_by_backend,
    validate_topic_contract,
)


class TestTopicMap:
    def test_total_topic_count_matches_paper(self):
        assert get_topic_count() == PAPER_TOPIC_COUNT

    def test_all_topics_are_topic_specs(self):
        assert all(isinstance(t, TopicSpec) for t in TOPIC_MAP)

    def test_all_topics_have_names(self):
        assert all(t.name.startswith("/") for t in TOPIC_MAP)

    def test_no_duplicate_topic_names(self):
        names = [t.name for t in TOPIC_MAP]
        assert len(names) == len(set(names)), (
            f"Duplicates: {set(n for n in names if names.count(n) > 1)}"
        )

    def test_all_topics_have_msg_type(self):
        assert all("/" in t.msg_type for t in TOPIC_MAP)

    def test_all_topics_have_backend(self):
        valid_backends = {"carla_bridge", "airsim_wrapper", "joint_sync", "workflow_topics"}
        assert all(t.backend in valid_backends for t in TOPIC_MAP)


class TestBackendCounts:
    def test_carla_bridge_count(self):
        counts = get_backend_counts()
        assert counts["carla_bridge"] == PAPER_BACKEND_COUNTS["carla_bridge"]

    def test_airsim_wrapper_count(self):
        counts = get_backend_counts()
        assert counts["airsim_wrapper"] == PAPER_BACKEND_COUNTS["airsim_wrapper"]

    def test_joint_sync_count(self):
        counts = get_backend_counts()
        assert counts["joint_sync"] == PAPER_BACKEND_COUNTS["joint_sync"]

    def test_workflow_topics_count(self):
        counts = get_backend_counts()
        assert counts["workflow_topics"] == PAPER_BACKEND_COUNTS["workflow_topics"]

    def test_sum_equals_total(self):
        counts = get_backend_counts()
        assert sum(counts.values()) == PAPER_TOPIC_COUNT


class TestValidateContract:
    def test_contract_is_valid(self):
        result = validate_topic_contract()
        assert result["valid"] is True, f"Issues: {result['issues']}"

    def test_total_matches(self):
        result = validate_topic_contract()
        assert result["total"] == result["paper_target"]


class TestTopicsByBackend:
    def test_all_backends_present(self):
        groups = get_topics_by_backend()
        assert set(groups.keys()) == {
            "carla_bridge",
            "airsim_wrapper",
            "joint_sync",
            "workflow_topics",
        }

    def test_carla_bridge_has_clock(self):
        groups = get_topics_by_backend()
        names = [t.name for t in groups["carla_bridge"]]
        assert "/clock" in names

    def test_airsim_wrapper_has_imu(self):
        groups = get_topics_by_backend()
        names = [t.name for t in groups["airsim_wrapper"]]
        assert "/airsim/drone/imu/imu_data" in names

    def test_joint_sync_has_tick(self):
        groups = get_topics_by_backend()
        names = [t.name for t in groups["joint_sync"]]
        assert "/carlaair/joint_tick" in names

    def test_workflow_topics_has_w1(self):
        groups = get_topics_by_backend()
        names = [t.name for t in groups["workflow_topics"]]
        assert "/carlaair/w1/landing_error" in names
        assert "/carlaair/w1/landing_status" in names
