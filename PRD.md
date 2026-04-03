# SIM-CARLAAIR — CARLA-Air Implementation PRD
## ANIMA Wave-7 Simulation Module

**Status:** In Progress — PRD-01 through PRD-03 complete
**Version:** 0.2
**Date:** 2026-04-03
**Paper:** CARLA-Air: Fly Drones Inside a CARLA World — A Unified Infrastructure for Air-Ground Embodied Intelligence
**Paper Link:** https://arxiv.org/abs/2603.28032
**Repo:** https://github.com/louiszengCN/CarlaAir
**Local Reference Repo:** `repositories/CarlaAir/`
**Functional Name:** `SIM-carlaair`
**Package Target:** `src/anima_sim_carlaair/`

## Executive Summary

SIM-CARLAAIR is not a novel learning model; it is an ANIMA wrapper that reproduces the CARLA-Air paper as a usable, testable simulator module. The build must preserve the paper’s defining properties: single-process CARLA + AirSim composition, dual native Python APIs, strict tick-level air/ground synchronization, coordinate-consistent sensor capture, and the five validated workflows in Section 5.

The local scaffold is still a template. It must first be normalized away from `RYUJIN` naming, then rebuilt around paper-faithful runtime orchestration, benchmark validation, API/ROS2 surfaces, and production packaging.

## Paper Verification Status

- [x] ArXiv ID verified
- [x] Local paper PDF present at `papers/2603.28032_CARLA-Air.pdf`
- [x] Reference repo vendored under `repositories/CarlaAir/`
- [x] Core architecture read from paper Section 3
- [x] Benchmark methodology and metrics extracted from Section 4 and Appendix A.1
- [x] Representative workflows extracted from Section 5
- [x] Release / build / source modification docs inspected in `repositories/CarlaAir/CarlaAir_Release/source/`
- [ ] Local CARLA-Air binary provisioned at the expected runtime mount
- [ ] Benchmarks replayed on target hardware
- [ ] ANIMA wrapper implemented

**Verdict:** READY FOR PRD/TASK MANUFACTURING

## What We Take From The Paper

- The **single-process** simulator topology from Sections 3.1–3.2.
- The **coordinate transform contract** in Section 3.3.
- The **asset import pipeline** in Section 3.4 and Appendix A.3.
- The **benchmark harness and reported targets** from Section 4 and Appendix A.1.
- The **five workflows (W1–W5)** from Section 5.
- The **distribution assumptions** in Appendix A.1: CARLA 0.9.16, AirSim 1.8.1, UE4.26, ports `2000/2001/41451`, and the `89/89` CARLA API plus `63` ROS2 topic summary.

## What We Skip

- Rebuilding Unreal Engine, CARLA core, or AirSim core from scratch inside this Python repo.
- Inventing a new simulator architecture that diverges from `CARLAAirGameMode` + composed `ASimModeBase`.
- Training a novel model beyond the RL environment wrapper described in Section 5.5.
- Any paper-unrelated MLX/CUDA abstraction work that does not serve the simulator workflows.

## What We Adapt

- We expose the simulator through an ANIMA Python package, API server, ROS2 bridge, and reproducibility scripts.
- We plan around the **existing local scaffold mismatch** by explicitly renaming `anima_ryujin` to `anima_sim_carlaair` in the first task.
- We treat the upstream binary and source tree as external runtime assets mounted into the ANIMA module, not vendored into the Python package proper.
- We keep evaluation faithful to the paper while allowing environment-specific deviation reports when hardware differs from the Appendix A.1 host.

## Architecture

### Paper-faithful runtime contract

- One launcher starts or attaches to the CARLA-Air runtime.
- One Python process owns both clients:
  - `carla.Client("localhost", 2000)`
  - `airsim.MultirotorClient(port=41451)`
- One shared tick state coordinates:
  - ground actors
  - aerial actor state
  - synchronized sensor packets
  - workflow-specific control outputs

### Canonical data objects

- `GroundPoseCm`: `(x_cm, y_cm, z_cm, qw, qx, qy, qz)`
- `AerialPoseNedM`: `(x_m, y_m, z_m, qw, qx, qy, qz)`
- `SensorFrameRGB`: `UInt8[H, W, 3]`
- `SensorFrameDepth`: `Float32[H, W]`
- `SensorFrameSemantic`: `UInt8[H, W]`
- `SensorFrameLidar`: `Float32[N, 4]`
- `JointTickState`: `(tick_id, world_time_s, weather_id, ground_pose, aerial_pose, sensor_packets)`

## Build Plan — Executable PRDs

> Total PRDs: 7 | Tasks: 29 | Status: 13/29 complete

| # | PRD | Title | Priority | Tasks | Status |
|---|---|---|---|---:|---|
| 1 | [PRD-01](prds/PRD-01-foundation.md) | Foundation & Config | P0 | 4 | ✅ |
| 2 | [PRD-02](prds/PRD-02-core-model.md) | Core Simulator Integration | P0 | 5 | ✅ |
| 3 | [PRD-03](prds/PRD-03-inference.md) | Workflow Runtime | P0 | 4 | ✅ |
| 4 | [PRD-04](prds/PRD-04-evaluation.md) | Evaluation | P1 | 4 | ⬜ |
| 5 | [PRD-05](prds/PRD-05-api-docker.md) | API & Docker | P1 | 4 | ⬜ |
| 6 | [PRD-06](prds/PRD-06-ros2.md) | ROS2 Integration | P1 | 4 | ⬜ |
| 7 | [PRD-07](prds/PRD-07-production.md) | Production | P2 | 4 | ⬜ |

## Success Criteria

- Paper topology is preserved: one shared world, two native clients, one synchronization contract.
- The five representative workflows have explicit ANIMA runners and configuration files.
- The benchmark suite records or checks the headline paper metrics:
  - moderate joint `19.8 ± 1.1 FPS`
  - traffic surveillance `20.1 ± 1.8 FPS`
  - 3-hour endurance `0` crashes / `0` API errors / `357` cycles
  - W1 final landing error `< 0.5 m`
  - W3 stream alignment `<= 1 tick`
  - W4 weather validation `14/14`
  - API contract summary `89/89` CARLA tests and `63` ROS2 topics

## Risks

- The repo still contains template naming and paths that do not match the intended module.
- CARLA-Air binary/runtime assets are external and currently not mounted into a stable local path.
- Some upstream claims are validated against a specific Appendix A.1 workstation and may not match developer hardware exactly.
- ROS2 coverage is summarized in the paper, but topic-by-topic validation must be reconstructed from the runtime and release docs.
