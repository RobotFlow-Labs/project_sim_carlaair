# PRD-06: ROS2 Integration

> Module: SIM-CARLAAIR | Priority: P1
> Depends on: PRD-03
> Status: ⬜ Not started

## Objective
Build a ROS2 bridge and launch surface that mirrors the paper’s preserved ROS2 contract and makes topic-level validation part of the module.

## Context (from paper)
The compatibility target is explicit: "A total of 63 ROS 2 topics are published across both simulation backends."

**Paper reference**: Section 1, Appendix A.1.1

## Acceptance Criteria
- [ ] ROS2 bridge can publish the paper-compatible topic families for ground, aerial, and generic simulator metadata.
- [ ] Launch configuration can start the bridge against an already running CARLA-Air runtime.
- [ ] Topic validation script checks count and grouped coverage, not just bridge startup.
- [ ] Test: `uv run pytest tests/test_ros2_topic_contract.py tests/test_ros2_launch_config.py -v` passes.

## Files to Create

| File | Purpose | Paper Ref | Est. Lines |
|---|---|---|---:|
| `src/anima_sim_carlaair/ros2/bridge.py` | Publish/relay core topic contract | App. A.1.1 | ~220 |
| `src/anima_sim_carlaair/ros2/topic_map.py` | Topic groups and schema map | App. A.1.1 | ~120 |
| `launch/sim_carlaair.launch.py` | ROS2 launch entrypoint | §1 / App. A.1.1 | ~70 |
| `configs/ros2.toml` | Topic enablement config | App. A.1.1 | ~40 |
| `tests/test_ros2_topic_contract.py` | Topic count / grouping tests | — | ~90 |
| `tests/test_ros2_launch_config.py` | Launch config tests | — | ~70 |

## Architecture Detail (from paper)

### Inputs
- `joint_tick_state: JointTickState`
- `topic_profile: Dict[str, bool]`
- `publish_rate_hz: Int32[1]`

### Outputs
- `sensor_msgs/Image`
- `sensor_msgs/Imu`
- `sensor_msgs/PointCloud2`
- `nav_msgs/Odometry`
- `topic_matrix_report: Dict[str, int]`

### Algorithm
```python
# Appendix A.1.1
TOPIC_GROUPS = {
    "carla": 43,
    "airsim": 14,
    "generic": 6,
}


def publish_joint_tick(node, tick):
    node.publish_imu(tick["aerial_imu"])
    node.publish_rgb(tick["ground_rgb"])
```

## Dependencies
```toml
rclpy = ">=3.3"
```

## Data Requirements
| Asset | Size | Path | Download |
|---|---:|---|---|
| ROS2 runtime | system | local ROS2 install | external system dependency |
| Topic spec notes | local | `repositories/CarlaAir/CarlaAir_Release/source/project_docs/SimWorld_Technical_Document.md` | DONE |

## Test Plan
```bash
uv run pytest tests/test_ros2_topic_contract.py tests/test_ros2_launch_config.py -v
```

## References
- Paper: Section 1, Appendix A.1.1
- Reference impl: `repositories/CarlaAir/CarlaAir_Release/source/project_docs/SimWorld_Technical_Document.md`
- Depends on: PRD-03
- Feeds into: PRD-07
