# SIM-CARLAAIR — Execution Ledger

Resume rule: Read this file completely before writing code. Resume from the first unchecked task on the critical path unless blocked.

## 1. Working Rules
- Work only inside `project_sim_carlaair/`
- Prefix commits with `[SIM-CARLAAIR]`
- Use `uv`, never `pip`
- Pin local development to Python `3.11`
- Preserve paper fidelity: single-process CARLA + AirSim, dual APIs, shared tick semantics

## 2. The Paper
- **Title**: CARLA-Air: Fly Drones Inside a CARLA World
- **ArXiv**: 2603.28032
- **Link**: https://arxiv.org/abs/2603.28032
- **Repo**: https://github.com/louiszengCN/CarlaAir
- **Verification status**: ArXiv ID ✅ | Repo vendored ✅ | Paper/appendix extracted ✅

## 3. Current Status
- **Date**: 2026-04-03
- **Phase**: PRD-04 evaluation
- **MVP Readiness**: 45%
- **Accomplished**:
  - Paper, assets, PRD suite, and task stack are in repo
  - Vendored `repositories/CarlaAir` tree is present and pushed
  - PRD-01 complete: package rename, Python 3.11 UV scaffold, settings model, repo validation, runtime ports
  - PRD-02 complete: core bridge contracts, coordinate transforms, sensor packets, asset registry, integration tests
  - PRD-03 complete: CLI, workflow runners, workflow configs, RL environment
- **Critical Path**:
  1. Start `PRD-0401` benchmark harness
  2. Add paper-table summaries and API/ROS2 evaluation reports
  3. Add API, ROS2, and release packaging
- **Blockers**:
  - Prebuilt CARLA-Air binary is not mounted yet

## 4. Runtime Assets
### Required
| Asset | Size | Path | Phase Needed |
|-------|------|------|--------------|
| Paper PDF | local | `papers/2603.28032_CARLA-Air.pdf` | PRD-01 |
| Reference source | vendored | `repositories/CarlaAir/` | PRD-01 |
| Prebuilt binary | ~19 GB | external mount | PRD-03+ |

### Binary Source
- Hugging Face: `https://huggingface.co/tianlezeng/CarlaAIr-v0.1.7`
- Set `ANIMA_SIM_CARLAAIR_BINARY_ROOT` after the runtime is downloaded/mounted

## 5. Hardware Targets
- Mac Studio M-series: local development, tests, config, API scaffolding
- CUDA/Linux host: runtime execution, benchmarks, RL workflow, ROS2 validation

## 6. Session Log
| Date | Agent | What Happened |
|------|-------|---------------|
| 2026-04-03 | ANIMA Research Agent | Generated PRD suite and task stack from paper + reference repo |
| 2026-04-03 | Codex | Started `anima-autopilot` build pass; converting scaffold from `RYUJIN` to `SIM-CARLAAIR` |
| 2026-04-03 | Codex | Completed PRD-01 and PRD-02 with 17 passing tests on Python 3.11 |
| 2026-04-03 | Codex | Completed PRD-03 and reached 26/26 passing tests on Python 3.11 |
