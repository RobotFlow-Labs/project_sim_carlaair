# SIM-CARLAAIR — ANIMA Module

> **CARLA-Air: Air-Ground Unified Simulation**
> Paper: [arXiv:2603.28032](https://arxiv.org/abs/2603.28032)

Part of the [ANIMA Intelligence Compiler Suite](https://github.com/RobotFlow-Labs) by AIFLOW LABS LIMITED.

## Domain
Simulation

## Status
- [x] Paper, assets, PRD suite, and task stack created
- [ ] PRD-01 foundation implementation
- [ ] Core simulator bridge and workflows
- [ ] Benchmark, API, ROS2, and production packaging

## Quick Start
```bash
cd project_sim_carlaair
uv venv .venv --python 3.11
uv sync
uv run pytest tests/test_settings.py tests/test_reference_repo.py -v
```

## Dependency Profiles
```bash
# Mac / local development
uv sync

# Apple Silicon runtime extras
uv sync --extra mlx

# Linux CUDA host after the prebuilt runtime is mounted
uv sync --extra cuda
```

## License
MIT — AIFLOW LABS LIMITED
