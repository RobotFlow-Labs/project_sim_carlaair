# PRD-05: API & Docker

> Module: SIM-CARLAAIR | Priority: P1
> Depends on: PRD-03
> Status: ⬜ Not started

## Objective
Expose the simulator workflows through a small FastAPI service and container/runtime definitions that mount the external CARLA-Air binary and dataset roots correctly.

## Context (from paper)
The paper’s runtime contract is explicitly server-based: "Two independent RPC servers run concurrently within the single process."

**Paper reference**: Section 3.1, Table 10, Section 7

## Acceptance Criteria
- [ ] FastAPI service exposes health, environment, benchmark, and workflow-run endpoints.
- [ ] Container config preserves CARLA-Air’s native ports `2000`, `2001`, and `41451`.
- [ ] Runtime mount checks fail early with clear errors if the external binary or maps are missing.
- [ ] Test: `uv run pytest tests/test_api_models.py tests/test_api_health.py -v` passes.

## Files to Create

| File | Purpose | Paper Ref | Est. Lines |
|---|---|---|---:|
| `src/anima_sim_carlaair/api/models.py` | Request/response schema | Table 10 / §5 | ~120 |
| `src/anima_sim_carlaair/api/server.py` | FastAPI app | §3.1 / §7 | ~160 |
| `src/anima_sim_carlaair/api/service.py` | Runtime service layer | §3.1 / Table 10 | ~160 |
| `docker/Dockerfile` | Service image | §7 / App. A.1 | ~60 |
| `docker/docker-compose.yml` | Local compose stack | Table 10 | ~60 |
| `.env.example` | Mounts, ports, dataset roots | App. A.1 | ~30 |
| `tests/test_api_models.py` | Schema tests | — | ~80 |
| `tests/test_api_health.py` | Endpoint tests | — | ~80 |

## Architecture Detail (from paper)

### Inputs
- `workflow_name: str`
- `profile_name: str`
- `runtime_root: Path`
- `dataset_root: Path`

### Outputs
- `healthz: {"carla_rpc": bool, "airsim_rpc": bool, "reference_repo": bool}`
- `workflow_run_id: str`
- `benchmark_report_path: str`

### Algorithm
```python
# Paper Section 3.1 / Table 10
from fastapi import FastAPI

app = FastAPI()


@app.get("/healthz")
def healthz():
    return {"carla_rpc_port": 2000, "carla_stream_port": 2001, "airsim_rpc_port": 41451}
```

## Dependencies
```toml
fastapi = ">=0.115"
uvicorn = ">=0.32"
httpx = ">=0.28"
```

## Data Requirements
| Asset | Size | Path | Download |
|---|---:|---|---|
| Binary runtime mount | ~19 GB | `/mnt/forge-data/simulators/carlaair/v0.1.7` | https://huggingface.co/tianlezeng/CarlaAIr-v0.1.7 |
| Dataset root | variable | `/mnt/forge-data/datasets/carlaair` | generated |

## Test Plan
```bash
uv run pytest tests/test_api_models.py tests/test_api_health.py -v
```

## References
- Paper: Section 3.1, Table 10, Section 7
- Reference impl: `repositories/CarlaAir/CarlaAir_Release/install/carla_air.sh`
- Depends on: PRD-03
- Feeds into: PRD-07
