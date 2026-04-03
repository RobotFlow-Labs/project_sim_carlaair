# PRD-01: Foundation & Config

> Module: SIM-CARLAAIR | Priority: P0
> Depends on: None
> Status: ⬜ Not started

## Objective
Normalize the scaffold into a paper-aligned `anima_sim_carlaair` package with reproducible config, asset resolution, and runtime discovery for the local paper/reference repo.

## Context (from paper)
CARLA-Air is explicitly framed as a runtime-preserving integration layer rather than a new standalone simulator: "Both CARLA and AirSim native Python APIs and ROS 2 interfaces are fully preserved."

**Paper reference**: Section 1, Section 3.1, Appendix A.1.1

## Acceptance Criteria
- [ ] `pyproject.toml`, `configs/default.toml`, and `src/` no longer use `RYUJIN` or `anima_ryujin`.
- [ ] A `ModuleSettings` model resolves local paper path, vendored repo path, optional binary root, and port defaults.
- [ ] A runtime discovery helper validates the expected binary/source mounts before workflows run.
- [ ] Test: `uv run pytest tests/test_settings.py tests/test_reference_repo.py -v` passes.

## Files to Create

| File | Purpose | Paper Ref | Est. Lines |
|---|---|---|---:|
| `src/anima_sim_carlaair/__init__.py` | Canonical package root | §1 | ~20 |
| `src/anima_sim_carlaair/settings.py` | Pydantic settings and paths | App. A.1 | ~140 |
| `src/anima_sim_carlaair/reference_repo.py` | Locate and validate `repositories/CarlaAir` | §3.1 / App. A.1 | ~120 |
| `src/anima_sim_carlaair/runtime_ports.py` | Canonical port map (`2000/2001/41451`) | Table 10 | ~40 |
| `tests/test_settings.py` | Config validation tests | — | ~90 |
| `tests/test_reference_repo.py` | Reference repo presence checks | — | ~80 |
| `configs/default.toml` | Correct module identity and defaults | App. A.1 | ~40 |

## Architecture Detail (from paper)

### Inputs
- `project_root: Path`
- `paper_pdf: Path`
- `reference_repo_root: Path`
- `binary_root: Path | None`
- `ports: Int[3] = (2000, 2001, 41451)`

### Outputs
- `ModuleSettings`
- `ReferenceRepoSummary`
- `RuntimePortMap`

### Algorithm
```python
# Paper Section 3.1 / Appendix A.1
from pathlib import Path
from pydantic_settings import BaseSettings


class ModuleSettings(BaseSettings):
    paper_pdf: Path
    reference_repo_root: Path
    carla_rpc_port: int = 2000
    carla_stream_port: int = 2001
    airsim_rpc_port: int = 41451


def detect_reference_repo(root: Path) -> dict:
    required = [
        root / "README.md",
        root / "CarlaAir_Release/source/ARCHITECTURE.md",
        root / "CarlaAir_Release/source/core_source/SimWorldGameMode.cpp",
    ]
    return {"ok": all(path.exists() for path in required), "required": required}
```

## Dependencies
```toml
pydantic = ">=2.7"
pydantic-settings = ">=2.3"
```

## Data Requirements
| Asset | Size | Path | Download |
|---|---:|---|---|
| Local paper PDF | local | `papers/2603.28032_CARLA-Air.pdf` | DONE |
| Vendored reference repo | local | `repositories/CarlaAir/` | DONE |
| Binary runtime | ~19 GB | `/mnt/forge-data/simulators/carlaair/v0.1.7` | https://huggingface.co/tianlezeng/CarlaAIr-v0.1.7 |

## Test Plan
```bash
uv run pytest tests/test_settings.py tests/test_reference_repo.py -v
```

## References
- Paper: Section 1, Section 3.1, Appendix A.1, Appendix A.1.1
- Reference impl: `repositories/CarlaAir/CarlaAir_Release/source/project_docs/SimWorld_Technical_Document.md`
- Feeds into: PRD-02, PRD-03
