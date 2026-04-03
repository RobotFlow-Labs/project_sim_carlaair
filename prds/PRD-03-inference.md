# PRD-03: Workflow Runtime

> Module: SIM-CARLAAIR | Priority: P0
> Depends on: PRD-02
> Status: ⬜ Not started

## Objective
Reproduce the five representative workflows from Section 5 as configurable ANIMA runtime entrypoints and CLI commands.

## Context (from paper)
The paper validates the platform through concrete workloads, not just subsystem claims: "All workflows share a common dual-client architecture."

**Paper reference**: Section 5.1–5.5, Table 6

## Acceptance Criteria
- [ ] W1 precision landing runner reaches the paper-style loop structure and records final horizontal error.
- [ ] W2 / W3 / W4 workflow runners emit paper-aligned artifact bundles.
- [ ] W5 RL environment exposes Gym-compatible reset/step semantics over the shared tick loop.
- [ ] CLI entrypoints can launch each workflow from TOML configs.
- [ ] Test: `uv run pytest tests/test_workflows_precision_landing.py tests/test_workflows_dataset_collection.py tests/test_rl_env.py -v` passes.

## Files to Create

| File | Purpose | Paper Ref | Est. Lines |
|---|---|---|---:|
| `src/anima_sim_carlaair/workflows/precision_landing.py` | W1 air-ground landing | §5.1 / Table 7 | ~180 |
| `src/anima_sim_carlaair/workflows/vln_vla.py` | W2 VLN/VLA data generation | §5.2 | ~140 |
| `src/anima_sim_carlaair/workflows/dataset_collection.py` | W3 synchronized dataset collection | §5.3 / Table 8 | ~220 |
| `src/anima_sim_carlaair/workflows/cross_view.py` | W4 cross-view perception | §5.4 / Table 9 | ~160 |
| `src/anima_sim_carlaair/workflows/rl_env.py` | W5 RL environment wrapper | §5.5 | ~200 |
| `src/anima_sim_carlaair/cli.py` | Unified CLI | §5 / Table 6 | ~120 |
| `configs/workflows/w1_precision_landing.toml` | W1 config | §5.1 | ~25 |
| `configs/workflows/w3_dataset_collection.toml` | W3 config | §5.3 | ~25 |
| `tests/test_workflows_precision_landing.py` | W1 tests | — | ~80 |
| `tests/test_workflows_dataset_collection.py` | W3 tests | — | ~90 |
| `tests/test_rl_env.py` | W5 tests | — | ~90 |

## Architecture Detail (from paper)

### Inputs
- `workflow_config: Dict[str, Any]`
- `joint_tick_state: JointTickState`
- `vehicle_pose_ned: Float32[7]`
- `drone_pose_ned: Float32[7]`
- `sensor_bundle: Dict[str, Array]`

### Outputs
- `w1_metrics: Dict[str, float]`
- `w3_record: Dict[str, Path]`
- `w4_pair: Dict[str, Array]`
- `rl_observation: Float32[M]`

### Algorithm
```python
# Paper Section 5 / Table 6
def run_precision_landing(world_bridge, controller_cfg):
    while not controller_cfg.done:
        tick = world_bridge.step_sync()
        target_ned = tick["vehicle_pose_ned"]
        command = compute_descent_command(tick["drone_pose_ned"], target_ned, controller_cfg)
        world_bridge.command_drone_velocity(command)
    return {"final_horizontal_error_m": controller_cfg.final_error_m}
```

## Dependencies
```toml
gymnasium = ">=1.0"
numpy = ">=2.0"
```

## Data Requirements
| Asset | Size | Path | Download |
|---|---:|---|---|
| W1 scenario output | generated | `/mnt/forge-data/datasets/carlaair/w1_precision_landing` | generated |
| W3 dataset root | generated | `/mnt/forge-data/datasets/carlaair/w3_sync_capture` | generated |
| W4 pair root | generated | `/mnt/forge-data/datasets/carlaair/w4_cross_view` | generated |

## Test Plan
```bash
uv run pytest tests/test_workflows_precision_landing.py tests/test_workflows_dataset_collection.py tests/test_rl_env.py -v
```

## References
- Paper: Section 5.1–5.5, Table 6, Table 7, Table 8, Table 9
- Reference impl: `repositories/CarlaAir/examples/quick_start_showcase.py`
- Reference impl: `repositories/CarlaAir/CarlaAir_Release/source/python_api/examples/data_collector.py`
- Depends on: PRD-02
- Feeds into: PRD-04, PRD-05, PRD-06
