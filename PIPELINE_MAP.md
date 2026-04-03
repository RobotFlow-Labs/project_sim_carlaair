# SIM-CARLAAIR — Pipeline Map

## Current Scaffold Mismatch

The repo still contains `RYUJIN` scaffold identifiers in:

- `pyproject.toml`
- `configs/default.toml`
- `src/anima_ryujin/`
- `NEXT_STEPS.md`
- `PRD.md`

PRD-01 and Task `PRD-0101` correct these before any paper-faithful simulator work begins.

## Paper Pipeline → Code / PRD Mapping

| Paper Component | Paper Section | Reference Repo Anchor | Our File | PRD |
|---|---|---|---|---|
| Single-process GameMode resolution | §3.2 | `repositories/CarlaAir/CarlaAir_Release/source/core_source/SimWorldGameMode.cpp` | `src/anima_sim_carlaair/core/world_bridge.py` | PRD-02 |
| Plugin dependency and dual-server bootstrap | §3.1 | `repositories/CarlaAir/CarlaAir_Release/source/project_docs/SimWorld_Technical_Document.md` | `src/anima_sim_carlaair/runtime/launch.py` | PRD-01 / PRD-03 |
| Coordinate conversion between CARLA and AirSim | §3.3 | `repositories/CarlaAir/examples/recording/trajectory_helpers.py` | `src/anima_sim_carlaair/core/coords.py` | PRD-02 |
| Asset import pipeline for custom actors | §3.4 / App. A.3 | `repositories/CarlaAir/CarlaAir_Release/source/FUTURE_DEVELOPMENT.md` | `src/anima_sim_carlaair/assets/registry.py` | PRD-02 |
| Benchmark harness | §4.1 | `repositories/CarlaAir/CarlaAir_Release/source/project_docs/v0.1_release_test_report.md` | `scripts/benchmark_paper_profiles.py` | PRD-04 |
| Frame-rate / memory / latency evaluation | §4.2–§4.4 | same as above | `src/anima_sim_carlaair/eval/report.py` | PRD-04 |
| W1 precision landing workflow | §5.1 | `repositories/CarlaAir/examples/quick_start_showcase.py` | `src/anima_sim_carlaair/workflows/precision_landing.py` | PRD-03 |
| W2 embodied navigation / VLA data generation | §5.2 | `repositories/CarlaAir/examples/air_ground_sync.py` | `src/anima_sim_carlaair/workflows/vln_vla.py` | PRD-03 |
| W3 synchronized 12-stream dataset collection | §5.3 | `repositories/CarlaAir/CarlaAir_Release/source/python_api/examples/data_collector.py` | `src/anima_sim_carlaair/workflows/dataset_collection.py` | PRD-03 |
| W4 cross-view perception | §5.4 | `repositories/CarlaAir/examples/sensor_gallery.py` | `src/anima_sim_carlaair/workflows/cross_view.py` | PRD-03 |
| W5 RL training environment | §5.5 | paper only + release docs | `src/anima_sim_carlaair/workflows/rl_env.py` | PRD-03 |
| API compatibility and ROS 2 contract | App. A.1.1 | release docs + runtime report | `src/anima_sim_carlaair/ros2/bridge.py` | PRD-06 |
| Binary release and production packaging | App. A.1 / §7 | `repositories/CarlaAir/CarlaAir_Release/install/README.md` | `docker/Dockerfile`, `scripts/package_release.py` | PRD-05 / PRD-07 |

## Data Flow

```text
Module config
  -> runtime launcher
  -> CARLA client (:2000) + AirSim client (:41451)
  -> shared-world tick loop
  -> coordinate alignment + sensor packet registry
  -> workflow runner (W1/W2/W3/W4/W5)
  -> evaluation / API / ROS2 / packaging surfaces
```

## Runtime Topology

```mermaid
flowchart LR
    A["SIM-CARLAAIR config"] --> B["Launcher"]
    B --> C["CARLA RPC :2000"]
    B --> D["AirSim RPC :41451"]
    C --> E["Shared UE4 world"]
    D --> E
    E --> F["Joint tick state"]
    F --> G["Workflows W1-W5"]
    F --> H["Benchmark harness"]
    F --> I["FastAPI service"]
    F --> J["ROS2 bridge"]
    G --> K["Artifacts / datasets / reports"]
```

## Output Surfaces

- `src/anima_sim_carlaair/core/*` holds the paper-faithful simulator abstractions.
- `src/anima_sim_carlaair/workflows/*` reproduces the five representative workflows from Section 5.
- `scripts/*` captures benchmark, validation, and release routines.
- `docker/*` packages the runtime and its external binary mounts.
- `src/anima_sim_carlaair/ros2/*` exposes the paper-compatible ROS 2 contract.
