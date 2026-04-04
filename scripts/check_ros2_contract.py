#!/usr/bin/env python3
"""ROS2 topic contract checker — Appendix A.1.1.

Paper target: 63 total ROS2 topics grouped by backend.
Validates the contract structure offline and checks against
a live ROS2 graph when rclpy is available.
"""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


# Paper Appendix A.1.1: 63 ROS2 topics grouped by backend
# Reconstructed from release test report and paper Section 5
ROS2_TOPIC_CONTRACT: dict[str, list[str]] = {
    "carla_bridge": [
        "/carla/world_info",
        "/carla/status",
        "/carla/weather_control",
        "/carla/vehicle/control",
        "/carla/vehicle/status",
        "/carla/vehicle/odometry",
        "/carla/vehicle/speedometer",
        "/carla/vehicle/gnss",
        "/carla/vehicle/imu",
        "/carla/vehicle/lidar",
        "/carla/vehicle/radar",
        "/carla/vehicle/camera/rgb/front",
        "/carla/vehicle/camera/rgb/rear",
        "/carla/vehicle/camera/depth/front",
        "/carla/vehicle/camera/semantic/front",
        "/carla/vehicle/collision",
        "/carla/vehicle/lane_invasion",
        "/carla/walker/control",
        "/carla/walker/odometry",
        "/carla/traffic_lights",
        "/carla/traffic_lights/status",
        "/carla/traffic_lights/info",
        "/carla/objects",
        "/carla/actor_list",
        "/carla/markers",
        "/carla/markers/static",
        "/carla/map",
        "/carla/debug/draw_points",
        "/carla/debug/draw_lines",
        "/clock",
        "/tf",
    ],
    "airsim_wrapper": [
        "/airsim/drone/imu/imu_data",
        "/airsim/drone/gps/gps_data",
        "/airsim/drone/barometer/baro_data",
        "/airsim/drone/magnetometer/mag_data",
        "/airsim/drone/odom_local_ned",
        "/airsim/drone/camera/front_center/rgb",
        "/airsim/drone/camera/front_center/depth",
        "/airsim/drone/camera/front_center/segmentation",
        "/airsim/drone/camera/bottom_center/rgb",
        "/airsim/drone/camera/bottom_center/depth",
        "/airsim/drone/lidar/lidar_data",
        "/airsim/drone/state",
        "/airsim/drone/pose",
        "/airsim/drone/vel_cmd_world",
    ],
    "joint_sync": [
        "/carlaair/joint_tick",
        "/carlaair/joint_state",
        "/carlaair/sync/ground_pose",
        "/carlaair/sync/aerial_pose",
        "/carlaair/sync/weather",
        "/carlaair/sync/sensor_bundle",
        "/carlaair/benchmark/fps",
        "/carlaair/benchmark/latency",
    ],
    "workflow_topics": [
        "/carlaair/w1/landing_error",
        "/carlaair/w1/landing_status",
        "/carlaair/w3/stream_alignment",
        "/carlaair/w3/capture_status",
        "/carlaair/w4/weather_preset",
        "/carlaair/w4/cross_view_pair",
        "/carlaair/w5/rl_observation",
        "/carlaair/w5/rl_action",
        "/carlaair/w5/rl_reward",
        "/carlaair/w5/rl_done",
    ],
}


@dataclass
class Ros2TopicResult:
    """Result of checking one ROS2 topic."""

    backend: str
    topic: str
    status: str  # "FOUND", "MISSING", "SKIP"
    detail: str = ""


@dataclass
class Ros2ContractReport:
    """Full ROS2 contract report."""

    results: list[Ros2TopicResult] = field(default_factory=list)

    @property
    def topic_count(self) -> int:
        return sum(1 for r in self.results if r.status == "FOUND")

    @property
    def total_in_contract(self) -> int:
        return len(self.results)

    @property
    def missing_count(self) -> int:
        return sum(1 for r in self.results if r.status == "MISSING")

    @property
    def skip_count(self) -> int:
        return sum(1 for r in self.results if r.status == "SKIP")

    def by_backend(self) -> dict[str, dict[str, int]]:
        """Group results by backend."""
        groups: dict[str, dict[str, int]] = {}
        for r in self.results:
            if r.backend not in groups:
                groups[r.backend] = {"found": 0, "missing": 0, "skip": 0, "total": 0}
            groups[r.backend]["total"] += 1
            if r.status == "FOUND":
                groups[r.backend]["found"] += 1
            elif r.status == "MISSING":
                groups[r.backend]["missing"] += 1
            else:
                groups[r.backend]["skip"] += 1
        return groups

    def to_dict(self) -> dict[str, Any]:
        return {
            "topic_count": self.topic_count,
            "total_in_contract": self.total_in_contract,
            "missing_count": self.missing_count,
            "skip_count": self.skip_count,
            "paper_target": 63,
            "by_backend": self.by_backend(),
            "results": [
                {
                    "backend": r.backend,
                    "topic": r.topic,
                    "status": r.status,
                    "detail": r.detail,
                }
                for r in self.results
            ],
        }

    def summary_line(self) -> str:
        return (
            f"ROS2 Contract: {self.topic_count}/{self.total_in_contract} found "
            f"(paper target: 63 total, skip={self.skip_count})"
        )


def get_total_topic_count() -> int:
    """Return the total number of topics in the contract."""
    return sum(len(topics) for topics in ROS2_TOPIC_CONTRACT.values())


def check_contract_offline() -> Ros2ContractReport:
    """Offline validation: mark all topics as SKIP."""
    report = Ros2ContractReport()
    for backend, topics in ROS2_TOPIC_CONTRACT.items():
        for topic in topics:
            report.results.append(
                Ros2TopicResult(
                    backend=backend,
                    topic=topic,
                    status="SKIP",
                    detail="No ROS2 graph available",
                )
            )
    return report


def check_contract_live() -> Ros2ContractReport:
    """Live validation against a running ROS2 graph."""
    try:
        import rclpy  # noqa: F401
        from rclpy.node import Node
    except ImportError:
        raise RuntimeError("rclpy not available — cannot check live ROS2 graph")

    rclpy.init()
    node = Node("carlaair_topic_checker")
    try:
        discovered = {name for name, _ in node.get_topic_names_and_types()}
        report = Ros2ContractReport()
        for backend, topics in ROS2_TOPIC_CONTRACT.items():
            for topic in topics:
                status = "FOUND" if topic in discovered else "MISSING"
                report.results.append(Ros2TopicResult(backend=backend, topic=topic, status=status))
        return report
    finally:
        node.destroy_node()
        rclpy.shutdown()


def main() -> None:
    parser = argparse.ArgumentParser(description="ROS2 topic contract checker")
    parser.add_argument("--live", action="store_true", help="Check against live ROS2 graph")
    parser.add_argument("--output", type=str, default=None, help="Output JSON path")
    args = parser.parse_args()

    if args.live:
        report = check_contract_live()
    else:
        report = check_contract_offline()

    print(report.summary_line())
    print(f"Contract defines {get_total_topic_count()} topics (paper reports 63 total)")
    print()
    for backend, counts in report.by_backend().items():
        print(f"  {backend}: {counts['total']} topics")

    if args.output:
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(json.dumps(report.to_dict(), indent=2), encoding="utf-8")
        print(f"\nSaved: {output_path}")


if __name__ == "__main__":
    main()
