# PRD-07: Production

> Module: SIM-CARLAAIR | Priority: P2
> Depends on: PRD-04, PRD-05, PRD-06
> Status: ⬜ Not started

## Objective
Package the ANIMA module as a repeatable runtime and release artifact with validation, limitation handling, and operator-facing docs.

## Context (from paper)
The release posture is a first-class claim: "CARLA-Air is released with both prebuilt binaries and full source code to support immediate adoption."

**Paper reference**: Appendix A.1, Section 6, Section 7

## Acceptance Criteria
- [ ] Release script creates a manifest that records paper version, runtime version, ports, maps, workflows, and benchmark outputs.
- [ ] Production validation bundles benchmark diffs, API compatibility, ROS2 contract, and mount checks into one report.
- [ ] Known paper limitations (map restart, actor density, multi-drone scale) are surfaced as explicit health flags.
- [ ] Test: `uv run pytest tests/test_release_manifest.py tests/test_limitations_matrix.py -v` passes.

## Files to Create

| File | Purpose | Paper Ref | Est. Lines |
|---|---|---|---:|
| `src/anima_sim_carlaair/release.py` | Release manifest and validation objects | §6 / §7 / App. A.1 | ~160 |
| `scripts/package_release.py` | Bundle module + reports | §7 / App. A.1 | ~120 |
| `scripts/validate_prod_bundle.py` | One-shot production validation | §6 / §7 | ~120 |
| `tests/test_release_manifest.py` | Manifest tests | — | ~80 |
| `tests/test_limitations_matrix.py` | Limitation and health-flag tests | — | ~70 |

## Architecture Detail (from paper)

### Inputs
- `build_metadata: Dict[str, str]`
- `benchmark_report: Path`
- `api_compat_report: Path`
- `ros2_contract_report: Path`

### Outputs
- `release_manifest.json`
- `production_validation.md`
- `hf_upload_spec.json`

### Algorithm
```python
# Paper Section 6 / 7
def build_release_manifest(version: str, benchmark_summary: dict) -> dict:
    return {
        "paper_arxiv": "2603.28032",
        "runtime_ports": [2000, 2001, 41451],
        "known_limitations": ["map_restart_required", "moderate_actor_density_validated"],
        "benchmarks": benchmark_summary,
    }
```

## Dependencies
```toml
rich = ">=13.9"
```

## Data Requirements
| Asset | Size | Path | Download |
|---|---:|---|---|
| Production validation report root | generated | `/mnt/forge-data/datasets/carlaair/reports` | generated |
| Release bundle root | generated | `/mnt/forge-data/simulators/carlaair/anima-bundles` | generated |

## Test Plan
```bash
uv run pytest tests/test_release_manifest.py tests/test_limitations_matrix.py -v
```

## References
- Paper: Section 6, Section 7, Appendix A.1
- Reference impl: `repositories/CarlaAir/README.md`
- Depends on: PRD-04, PRD-05, PRD-06
