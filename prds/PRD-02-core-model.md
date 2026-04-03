# PRD-02: Core Simulator Integration

> Module: SIM-CARLAAIR | Priority: P0
> Depends on: PRD-01
> Status: ⬜ Not started

## Objective
Encode the paper’s single-process CARLA-Air contracts inside a Python ANIMA abstraction layer: joint tick state, coordinate mapping, sensor packet registry, and asset registry.

## Context (from paper)
The paper’s central design claim is structural, not statistical: "The aerial flight actor is then composed into the world during the engine’s BeginPlay phase, after ground initialization is complete."

**Paper reference**: Section 3.1–3.4

## Acceptance Criteria
- [ ] A `JointWorldBridge` object exposes a single shared-tick abstraction over both native clients.
- [ ] CARLA ↔ AirSim pose conversion implements the equations from Section 3.3, including Z-axis sign flip and cm→m scaling.
- [ ] Sensor packet types cover RGB, depth, semantic, LiDAR, radar, IMU, GNSS, barometry, and workflow metadata.
- [ ] Asset registry plans for built-in maps, user-imported vehicles/UAVs, and scenario assets.
- [ ] Test: `uv run pytest tests/test_coords.py tests/test_joint_world_bridge.py tests/test_sensor_packets.py -v` passes.

## Files to Create

| File | Purpose | Paper Ref | Est. Lines |
|---|---|---|---:|
| `src/anima_sim_carlaair/core/world_bridge.py` | Dual-client shared-world bridge | §3.1–§3.2 | ~220 |
| `src/anima_sim_carlaair/core/coords.py` | CARLA↔NED transforms | §3.3 | ~120 |
| `src/anima_sim_carlaair/core/sensors.py` | Sensor packet contracts | §1 / §5.3 / §5.4 | ~180 |
| `src/anima_sim_carlaair/assets/registry.py` | Maps, assets, import metadata | §3.4 / App. A.3 | ~120 |
| `tests/test_coords.py` | Transform unit tests | — | ~80 |
| `tests/test_joint_world_bridge.py` | Bridge contract tests | — | ~100 |
| `tests/test_sensor_packets.py` | Sensor packet shape tests | — | ~100 |

## Architecture Detail (from paper)

### Inputs
- `ground_pose_cm: Float32[7]`
- `aerial_pose_ned_m: Float32[7]`
- `rgb_frame: UInt8[H, W, 3]`
- `depth_frame: Float32[H, W]`
- `semantic_frame: UInt8[H, W]`
- `lidar_points: Float32[N, 4]`
- `tick_id: Int64[1]`

### Outputs
- `joint_tick_state: Dict[str, object]`
- `pose_pair: Dict[str, Float32[7]]`
- `sensor_packet_bundle: Dict[str, Any]`
- `asset_descriptor: Dict[str, str]`

### Algorithm
```python
# Paper Section 3.2 / 3.3
from dataclasses import dataclass
import numpy as np


@dataclass
class JointTickState:
    tick_id: int
    world_time_s: float
    weather_id: str
    ground_pose_cm: np.ndarray
    aerial_pose_ned_m: np.ndarray
    sensor_packets: dict


def carla_pose_to_ned(p_xyz_cm: np.ndarray, origin_xyz_cm: np.ndarray) -> np.ndarray:
    delta_cm = p_xyz_cm - origin_xyz_cm
    return np.array([delta_cm[0], delta_cm[1], -delta_cm[2]], dtype=np.float32) / 100.0
```

## Dependencies
```toml
numpy = ">=2.0"
opencv-python = ">=4.10"
```

## Data Requirements
| Asset | Size | Path | Download |
|---|---:|---|---|
| Core source anchors | local | `repositories/CarlaAir/CarlaAir_Release/source/core_source/` | DONE |
| Workflow examples | local | `repositories/CarlaAir/examples/` | DONE |
| Install settings template | local | `repositories/CarlaAir/CarlaAir_Release/install/settings.json` | DONE |

## Test Plan
```bash
uv run pytest tests/test_coords.py tests/test_joint_world_bridge.py tests/test_sensor_packets.py -v
```

## References
- Paper: Section 3.1–3.4
- Reference impl: `repositories/CarlaAir/CarlaAir_Release/source/core_source/SimWorldGameMode.cpp`
- Reference impl: `repositories/CarlaAir/CarlaAir_Release/source/core_source/SimModeBase.cpp`
- Depends on: PRD-01
- Feeds into: PRD-03, PRD-04, PRD-06
