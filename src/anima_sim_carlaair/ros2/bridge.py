"""ROS2 bridge — publishes CARLA-Air joint tick state to topic contract.

Paper Appendix A.1.1: 63 ROS2 topics across 4 backends.
This bridge operates without rclpy when in offline/test mode,
and publishes real messages when rclpy is available.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any, Protocol

from anima_sim_carlaair.core.sensors import JointTickState
from anima_sim_carlaair.ros2.topic_map import (
    get_topics_by_backend,
)


class Publisher(Protocol):
    def publish(self, msg: Any) -> None: ...


@dataclass
class OfflinePublisher:
    """Mock publisher for testing without rclpy."""

    topic: str
    msg_type: str
    published: list[dict[str, Any]] = field(default_factory=list)

    def publish(self, msg: Any) -> None:
        self.published.append({"topic": self.topic, "data": msg})


@dataclass
class BridgeConfig:
    """Configuration for the ROS2 bridge."""

    enabled_backends: list[str] = field(
        default_factory=lambda: ["carla_bridge", "airsim_wrapper", "joint_sync", "workflow_topics"]
    )
    publish_rate_hz: float = 20.0
    node_name: str = "carlaair_bridge"
    offline: bool = True


class CarlaAirBridge:
    """ROS2 bridge for CARLA-Air joint tick state.

    In offline mode (default), creates mock publishers.
    In live mode, creates real rclpy publishers.
    """

    def __init__(self, config: BridgeConfig | None = None) -> None:
        self.config = config or BridgeConfig()
        self._publishers: dict[str, Publisher] = {}
        self._node: Any = None
        self._tick_count = 0

        if self.config.offline:
            self._init_offline()
        else:
            self._init_live()

    def _init_offline(self) -> None:
        topics = get_topics_by_backend()
        for backend in self.config.enabled_backends:
            for spec in topics.get(backend, []):
                self._publishers[spec.name] = OfflinePublisher(
                    topic=spec.name, msg_type=spec.msg_type
                )

    def _init_live(self) -> None:
        try:
            import rclpy
            from rclpy.node import Node
            from std_msgs.msg import String, Float32, Bool, Int32

            if not rclpy.ok():
                rclpy.init()
            self._node = Node(self.config.node_name)

            msg_class_map = {
                "std_msgs/String": String,
                "std_msgs/Float32": Float32,
                "std_msgs/Bool": Bool,
                "std_msgs/Int32": Int32,
            }

            topics = get_topics_by_backend()
            for backend in self.config.enabled_backends:
                for spec in topics.get(backend, []):
                    msg_cls = msg_class_map.get(spec.msg_type, String)
                    pub = self._node.create_publisher(msg_cls, spec.name, spec.qos_depth)
                    self._publishers[spec.name] = pub
        except ImportError:
            self._init_offline()

    @property
    def topic_count(self) -> int:
        return len(self._publishers)

    @property
    def topics(self) -> list[str]:
        return sorted(self._publishers.keys())

    def publish_tick(self, tick: JointTickState) -> int:
        """Publish a joint tick state to all relevant topics."""
        self._tick_count += 1
        published = 0

        tick_data = tick.to_dict()
        tick_json = json.dumps(tick_data, default=str)

        # Joint sync topics
        for topic_name in ["/carlaair/joint_tick", "/carlaair/joint_state"]:
            if topic_name in self._publishers:
                self._publishers[topic_name].publish(tick_json)
                published += 1

        # Pose topics
        if "/carlaair/sync/ground_pose" in self._publishers:
            self._publishers["/carlaair/sync/ground_pose"].publish(
                str(tick.ground_pose_cm.tolist())
            )
            published += 1

        if "/carlaair/sync/aerial_pose" in self._publishers:
            self._publishers["/carlaair/sync/aerial_pose"].publish(
                str(tick.aerial_pose_ned_m.tolist())
            )
            published += 1

        if "/carlaair/sync/weather" in self._publishers:
            self._publishers["/carlaair/sync/weather"].publish(tick.weather_id)
            published += 1

        return published

    def publish_workflow_result(self, workflow: str, key: str, value: Any) -> bool:
        """Publish a workflow-specific result."""
        topic = f"/carlaair/{workflow.lower()}/{key}"
        if topic in self._publishers:
            self._publishers[topic].publish(str(value))
            return True
        return False

    def get_stats(self) -> dict[str, Any]:
        backends_active = set()
        topics_by_backend = get_topics_by_backend()
        for backend, specs in topics_by_backend.items():
            for spec in specs:
                if spec.name in self._publishers:
                    backends_active.add(backend)
                    break
        return {
            "topic_count": self.topic_count,
            "tick_count": self._tick_count,
            "backends_active": sorted(backends_active),
            "offline": self.config.offline,
        }

    def shutdown(self) -> None:
        if self._node is not None:
            self._node.destroy_node()
            try:
                import rclpy

                rclpy.shutdown()
            except Exception:
                pass
