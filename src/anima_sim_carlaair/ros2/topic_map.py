"""ROS2 topic groups and schema map — paper Appendix A.1.1.

Paper target: 63 total ROS2 topics across carla_bridge (31), airsim_wrapper (14),
joint_sync (8), and workflow_topics (10).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True, slots=True)
class TopicSpec:
    """One ROS2 topic specification."""

    name: str
    msg_type: str
    backend: str
    description: str = ""
    qos_depth: int = 10


# Paper Appendix A.1.1: 63 ROS2 topics
# Grouped by backend from the release test report
TOPIC_MAP: list[TopicSpec] = [
    # --- CARLA Bridge (31 topics) ---
    TopicSpec("/carla/world_info", "carla_msgs/CarlaWorldInfo", "carla_bridge"),
    TopicSpec("/carla/status", "carla_msgs/CarlaStatus", "carla_bridge"),
    TopicSpec("/carla/weather_control", "carla_msgs/CarlaWeatherParameters", "carla_bridge"),
    TopicSpec("/carla/vehicle/control", "carla_msgs/CarlaEgoVehicleControl", "carla_bridge"),
    TopicSpec("/carla/vehicle/status", "carla_msgs/CarlaEgoVehicleStatus", "carla_bridge"),
    TopicSpec("/carla/vehicle/odometry", "nav_msgs/Odometry", "carla_bridge"),
    TopicSpec("/carla/vehicle/speedometer", "std_msgs/Float32", "carla_bridge"),
    TopicSpec("/carla/vehicle/gnss", "sensor_msgs/NavSatFix", "carla_bridge"),
    TopicSpec("/carla/vehicle/imu", "sensor_msgs/Imu", "carla_bridge"),
    TopicSpec("/carla/vehicle/lidar", "sensor_msgs/PointCloud2", "carla_bridge"),
    TopicSpec("/carla/vehicle/radar", "sensor_msgs/PointCloud2", "carla_bridge"),
    TopicSpec("/carla/vehicle/camera/rgb/front", "sensor_msgs/Image", "carla_bridge"),
    TopicSpec("/carla/vehicle/camera/rgb/rear", "sensor_msgs/Image", "carla_bridge"),
    TopicSpec("/carla/vehicle/camera/depth/front", "sensor_msgs/Image", "carla_bridge"),
    TopicSpec("/carla/vehicle/camera/semantic/front", "sensor_msgs/Image", "carla_bridge"),
    TopicSpec("/carla/vehicle/collision", "carla_msgs/CarlaCollisionEvent", "carla_bridge"),
    TopicSpec("/carla/vehicle/lane_invasion", "carla_msgs/CarlaLaneInvasionEvent", "carla_bridge"),
    TopicSpec("/carla/walker/control", "carla_msgs/CarlaWalkerControl", "carla_bridge"),
    TopicSpec("/carla/walker/odometry", "nav_msgs/Odometry", "carla_bridge"),
    TopicSpec("/carla/traffic_lights", "carla_msgs/CarlaTrafficLightStatusList", "carla_bridge"),
    TopicSpec(
        "/carla/traffic_lights/status", "carla_msgs/CarlaTrafficLightStatusList", "carla_bridge"
    ),
    TopicSpec("/carla/traffic_lights/info", "carla_msgs/CarlaTrafficLightInfoList", "carla_bridge"),
    TopicSpec("/carla/objects", "derived_object_msgs/ObjectArray", "carla_bridge"),
    TopicSpec("/carla/actor_list", "carla_msgs/CarlaActorList", "carla_bridge"),
    TopicSpec("/carla/markers", "visualization_msgs/MarkerArray", "carla_bridge"),
    TopicSpec("/carla/markers/static", "visualization_msgs/MarkerArray", "carla_bridge"),
    TopicSpec("/carla/map", "std_msgs/String", "carla_bridge"),
    TopicSpec("/carla/debug/draw_points", "visualization_msgs/Marker", "carla_bridge"),
    TopicSpec("/carla/debug/draw_lines", "visualization_msgs/Marker", "carla_bridge"),
    TopicSpec("/clock", "rosgraph_msgs/Clock", "carla_bridge"),
    TopicSpec("/tf", "tf2_msgs/TFMessage", "carla_bridge"),
    # --- AirSim Wrapper (14 topics) ---
    TopicSpec("/airsim/drone/imu/imu_data", "sensor_msgs/Imu", "airsim_wrapper"),
    TopicSpec("/airsim/drone/gps/gps_data", "sensor_msgs/NavSatFix", "airsim_wrapper"),
    TopicSpec("/airsim/drone/barometer/baro_data", "sensor_msgs/FluidPressure", "airsim_wrapper"),
    TopicSpec("/airsim/drone/magnetometer/mag_data", "sensor_msgs/MagneticField", "airsim_wrapper"),
    TopicSpec("/airsim/drone/odom_local_ned", "nav_msgs/Odometry", "airsim_wrapper"),
    TopicSpec("/airsim/drone/camera/front_center/rgb", "sensor_msgs/Image", "airsim_wrapper"),
    TopicSpec("/airsim/drone/camera/front_center/depth", "sensor_msgs/Image", "airsim_wrapper"),
    TopicSpec(
        "/airsim/drone/camera/front_center/segmentation", "sensor_msgs/Image", "airsim_wrapper"
    ),
    TopicSpec("/airsim/drone/camera/bottom_center/rgb", "sensor_msgs/Image", "airsim_wrapper"),
    TopicSpec("/airsim/drone/camera/bottom_center/depth", "sensor_msgs/Image", "airsim_wrapper"),
    TopicSpec("/airsim/drone/lidar/lidar_data", "sensor_msgs/PointCloud2", "airsim_wrapper"),
    TopicSpec("/airsim/drone/state", "std_msgs/String", "airsim_wrapper"),
    TopicSpec("/airsim/drone/pose", "geometry_msgs/PoseStamped", "airsim_wrapper"),
    TopicSpec("/airsim/drone/vel_cmd_world", "geometry_msgs/Twist", "airsim_wrapper"),
    # --- Joint Sync (8 topics) ---
    TopicSpec("/carlaair/joint_tick", "std_msgs/String", "joint_sync"),
    TopicSpec("/carlaair/joint_state", "std_msgs/String", "joint_sync"),
    TopicSpec("/carlaair/sync/ground_pose", "geometry_msgs/PoseStamped", "joint_sync"),
    TopicSpec("/carlaair/sync/aerial_pose", "geometry_msgs/PoseStamped", "joint_sync"),
    TopicSpec("/carlaair/sync/weather", "std_msgs/String", "joint_sync"),
    TopicSpec("/carlaair/sync/sensor_bundle", "std_msgs/String", "joint_sync"),
    TopicSpec("/carlaair/benchmark/fps", "std_msgs/Float32", "joint_sync"),
    TopicSpec("/carlaair/benchmark/latency", "std_msgs/Float32", "joint_sync"),
    # --- Workflow Topics (10 topics) ---
    TopicSpec("/carlaair/w1/landing_error", "std_msgs/Float32", "workflow_topics"),
    TopicSpec("/carlaair/w1/landing_status", "std_msgs/String", "workflow_topics"),
    TopicSpec("/carlaair/w3/stream_alignment", "std_msgs/Int32", "workflow_topics"),
    TopicSpec("/carlaair/w3/capture_status", "std_msgs/String", "workflow_topics"),
    TopicSpec("/carlaair/w4/weather_preset", "std_msgs/String", "workflow_topics"),
    TopicSpec("/carlaair/w4/cross_view_pair", "std_msgs/String", "workflow_topics"),
    TopicSpec("/carlaair/w5/rl_observation", "std_msgs/String", "workflow_topics"),
    TopicSpec("/carlaair/w5/rl_action", "std_msgs/String", "workflow_topics"),
    TopicSpec("/carlaair/w5/rl_reward", "std_msgs/Float32", "workflow_topics"),
    TopicSpec("/carlaair/w5/rl_done", "std_msgs/Bool", "workflow_topics"),
]

PAPER_TOPIC_COUNT = 63

# Group counts from paper
PAPER_BACKEND_COUNTS = {
    "carla_bridge": 31,
    "airsim_wrapper": 14,
    "joint_sync": 8,
    "workflow_topics": 10,
}


def get_topic_count() -> int:
    return len(TOPIC_MAP)


def get_topics_by_backend() -> dict[str, list[TopicSpec]]:
    groups: dict[str, list[TopicSpec]] = {}
    for spec in TOPIC_MAP:
        groups.setdefault(spec.backend, []).append(spec)
    return groups


def get_backend_counts() -> dict[str, int]:
    return {backend: len(topics) for backend, topics in get_topics_by_backend().items()}


def validate_topic_contract() -> dict[str, Any]:
    """Validate that our topic map matches the paper's contract."""
    actual_counts = get_backend_counts()
    total = get_topic_count()
    issues: list[str] = []

    if total != PAPER_TOPIC_COUNT:
        issues.append(f"Total topics: {total} (paper: {PAPER_TOPIC_COUNT})")

    for backend, expected in PAPER_BACKEND_COUNTS.items():
        actual = actual_counts.get(backend, 0)
        if actual != expected:
            issues.append(f"{backend}: {actual} (paper: {expected})")

    return {
        "valid": len(issues) == 0,
        "total": total,
        "paper_target": PAPER_TOPIC_COUNT,
        "backend_counts": actual_counts,
        "paper_backend_counts": PAPER_BACKEND_COUNTS,
        "issues": issues,
    }
