"""ROS2 launch file for CARLA-Air bridge.

Usage:
    ros2 launch sim_carlaair sim_carlaair.launch.py
    ros2 launch sim_carlaair sim_carlaair.launch.py offline:=false
"""

from __future__ import annotations

import os
from pathlib import Path

# ROS2 launch imports (optional — works offline for testing)
try:
    from launch import LaunchDescription
    from launch.actions import DeclareLaunchArgument, ExecuteProcess
    from launch.substitutions import LaunchConfiguration

    HAS_LAUNCH = True
except ImportError:
    HAS_LAUNCH = False


# Launch config as plain dict (always available for testing)
LAUNCH_CONFIG = {
    "node_name": "carlaair_bridge",
    "publish_rate_hz": 20.0,
    "offline": True,
    "enabled_backends": [
        "carla_bridge",
        "airsim_wrapper",
        "joint_sync",
        "workflow_topics",
    ],
    "carla_rpc_port": 2000,
    "carla_stream_port": 2001,
    "airsim_rpc_port": 41451,
}


def generate_launch_description():
    """Generate the ROS2 launch description."""
    if not HAS_LAUNCH:
        raise RuntimeError(
            "ROS2 launch not available. Install ros2 launch packages or use offline mode."
        )

    return LaunchDescription([
        DeclareLaunchArgument("offline", default_value="true"),
        DeclareLaunchArgument("publish_rate_hz", default_value="20.0"),
        DeclareLaunchArgument("carla_rpc_port", default_value="2000"),
        DeclareLaunchArgument("airsim_rpc_port", default_value="41451"),
        ExecuteProcess(
            cmd=[
                "python3", "-m", "anima_sim_carlaair.ros2.bridge",
                "--offline", LaunchConfiguration("offline"),
                "--rate", LaunchConfiguration("publish_rate_hz"),
            ],
            output="screen",
        ),
    ])
