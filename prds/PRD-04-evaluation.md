# PRD-04: Evaluation

> Module: SIM-CARLAAIR | Priority: P1
> Depends on: PRD-03
> Status: ⬜ Not started

## Objective
Translate the paper’s benchmark tables and compatibility claims into executable scripts and ANIMA validation reports.

## Context (from paper)
The paper specifies an explicit harness: "Each profile uses Tw = 200 warm-up ticks and Tm = 2,000 measurement ticks."

**Paper reference**: Section 4.1–4.4, Appendix A.1.1

## Acceptance Criteria
- [ ] Benchmark harness implements the paper’s warm-up, measurement, and latency loops.
- [ ] The report includes Table 3/4/5/11 values and an explicit diff-vs-paper section.
- [ ] API compatibility script records `89/89` CARLA status when the runtime is available.
- [ ] ROS2 contract report records `63 total` topics and groups them by backend.
- [ ] Test: `uv run pytest tests/test_benchmark_profiles.py tests/test_eval_report.py -v` passes.

## Files to Create

| File | Purpose | Paper Ref | Est. Lines |
|---|---|---|---:|
| `scripts/benchmark_paper_profiles.py` | Table 3/4/5 harness | §4.1–§4.4 | ~220 |
| `scripts/check_api_compat.py` | Appendix A.1.1 compatibility checker | App. A.1.1 | ~120 |
| `scripts/check_ros2_contract.py` | ROS2 topic matrix checker | App. A.1.1 | ~120 |
| `src/anima_sim_carlaair/eval/report.py` | Markdown/JSON report writer | §4 / App. A.1.1 | ~150 |
| `tests/test_benchmark_profiles.py` | Harness unit tests | — | ~90 |
| `tests/test_eval_report.py` | Report tests | — | ~80 |

## Architecture Detail (from paper)

### Inputs
- `profile_name: str`
- `warmup_ticks: Int32[1] = 200`
- `measurement_ticks: Int32[1] = 2000`
- `latency_calls: Int32[1] = 5000`
- `metric_stream: Float32[T]`

### Outputs
- `fps_summary: Dict[str, float]`
- `vram_summary: Dict[str, float]`
- `latency_summary_us: Dict[str, float]`
- `compat_report: Dict[str, Any]`

### Algorithm
```python
# Paper Section 4.1
def run_profile(world_bridge, workload, warmup_ticks=200, measurement_ticks=2000):
    for _ in range(warmup_ticks):
        world_bridge.step_sync()
    fps = []
    for _ in range(measurement_ticks):
        fps.append(world_bridge.measure_tick_rate())
    return summarize_rates(fps)
```

## Dependencies
```toml
pandas = ">=2.2"
numpy = ">=2.0"
```

## Data Requirements
| Asset | Size | Path | Download |
|---|---:|---|---|
| Benchmark logs | generated | `/mnt/forge-data/datasets/carlaair/benchmarks` | generated |
| CARLA API test harness | runtime | `/mnt/forge-data/simulators/carlaair/v0.1.7/PythonAPI/test` | bundled with runtime |

## Test Plan
```bash
uv run pytest tests/test_benchmark_profiles.py tests/test_eval_report.py -v
```

## References
- Paper: Section 4.1–4.4, Table 3, Table 4, Table 5, Appendix A.1.1
- Reference impl: `repositories/CarlaAir/CarlaAir_Release/source/project_docs/v0.1_release_test_report.md`
- Depends on: PRD-03
- Feeds into: PRD-07
