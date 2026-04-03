# SIM-CARLAAIR

## Paper
**CARLA-Air: Air-Ground Unified Simulation**
arXiv: https://arxiv.org/abs/2603.28032

## Module Identity
- Codename: SIM-CARLAAIR
- Domain: Simulation
- Part of ANIMA Intelligence Compiler Suite

## Structure
```
project_sim_carlaair/
├── pyproject.toml
├── configs/
├── src/anima_sim_carlaair/
├── tests/
├── scripts/
├── papers/          # Paper PDF
├── AGENTS.md        # This file
├── NEXT_STEPS.md
├── ASSETS.md
└── PRD.md
```

## Commands
```bash
uv sync
uv run pytest
uv run ruff check src/ tests/
uv run ruff format src/ tests/
```

## Conventions
- Package manager: uv (never pip)
- Build backend: hatchling
- Python: >=3.10
- Config: TOML + Pydantic BaseSettings
- Lint: ruff
- Git commit prefix: [SIM-CARLAAIR]
