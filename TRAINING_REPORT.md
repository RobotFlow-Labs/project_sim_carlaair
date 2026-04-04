# SIM-CARLAAIR — Build & Export Report

> **Paper**: CARLA-Air: Fly Drones Inside a CARLA World (arXiv 2603.28032)
> **Module**: SIM-CARLAAIR v0.1.0
> **Date**: 2026-04-04
> **Hardware**: 8x NVIDIA L4 (23GB each), CUDA 12.8, PyTorch 2.11.0+cu128

## Module Type

This is a **simulator wrapper**, not a neural training module. No model training was performed. The exported pipeline covers the CUDA-accelerated sensor processing operations.

## Build Summary

| Metric | Value |
|--------|-------|
| PRDs completed | 7/7 |
| Tasks completed | 29/29 |
| Tests passing | 165/165 |
| Code review issues | 16 found, 16 fixed |
| Python version | 3.11.14 |
| Package manager | uv |
| Lint | ruff (0 errors) |

## Paper Fidelity

| Paper Claim | Implementation |
|-------------|---------------|
| Single-process CARLA+AirSim | JointWorldBridge with dual clients |
| Coordinate transform (§3.3) | CUDA kernel: 18.6x speedup |
| 5 workflows (§5.1–5.5) | W1–W5 runners + configs |
| Benchmark harness (§4.1) | 200 warmup + 2000 measurement ticks |
| 89/89 CARLA API tests (Table 11) | 89-test contract checker (offline verified) |
| 63 ROS2 topics (Table 11) | 63-topic contract + bridge + launch |
| 5 known limitations (§6) | Documented in release manifest |

## Export Pipeline

| Format | File | Size |
|--------|------|------|
| PyTorch | carlaair_pipeline.pth | 2.2 KB |
| SafeTensors | carlaair_pipeline.safetensors | 236 B |
| ONNX | carlaair_pipeline.onnx | 4.2 KB |
| TensorRT FP32 | carlaair_pipeline_fp32.trt | 161 KB |
| TensorRT FP16 | carlaair_pipeline_fp16.trt | 321 KB |

## CUDA Kernels (shared_infra)

| Kernel | Speedup | Operation |
|--------|---------|-----------|
| airground_coord_transform | 6.7–18.6x | CARLA cm ↔ AirSim NED m pose conversion |
| multiview_compositor | 16.3–40.8x | Depth-ordered K-view compositing (W3 12-stream) |
| sensor_bundle_pack | fused | RGB+Depth+Semantic packing + normalization |

## Runtime Assets

| Asset | Size | Status |
|-------|------|--------|
| Paper PDF | 13.9 MB | ✅ Present |
| Reference repo (vendored) | 2345 files | ✅ Present |
| CARLA-Air v0.1.7 binary | 24 GB (extracted) | ✅ Downloaded + extracted |
| CARLA Python API | v0.9.16 | ✅ Installed |
| AirSim Python API | v1.8.1 | ✅ Installed |

## Docker Serving

| File | Purpose |
|------|---------|
| Dockerfile.serve | 3-layer build from anima-serve:jazzy |
| docker-compose.serve.yml | serve/ros2/api/test profiles |
| anima_module.yaml | Module manifest for registry |
| serve.py | SimCarlaAirNode(AnimaNode) |
| .env.serve | Runtime config |

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| /healthz | GET | Runtime health + port status |
| /environment | GET | Paths, maps, hardware info |
| /workflow/run | POST | Execute W1–W5 workflows |
| /benchmark/run | POST | Run paper benchmark profiles |
| /compat/api | GET | CARLA API compat (89 tests) |
| /compat/ros2 | GET | ROS2 topic contract (63 topics) |

## HuggingFace

- **Repo**: `ilessio-aiflowlab/project_sim_carlaair`
- **Contents**: All 5 export formats + model card
- **Status**: Pushed

## Known Limitations (from paper §6)

| ID | Issue | Severity |
|----|-------|----------|
| LIM-001 | Map restart required between loads | Medium |
| LIM-002 | Max ~10 autopilot vehicles with drone active | Medium |
| LIM-003 | Single drone only (multi-drone untested) | Low |
| LIM-004 | Walker AI movement speed limited | Low |
| LIM-005 | SimpleFlight controller only | Info |

## Production Readiness

| Check | Status |
|-------|--------|
| Binary mount | ✅ PASS |
| Reference repo | ✅ PASS |
| API compat contract | ⏭️ SKIP (needs live runtime) |
| ROS2 topic contract | ✅ PASS (63/63) |
| Limitations documented | ✅ PASS (5/5) |
| Asset verification | ✅ 21/21 OK |
| Exports pushed to HF | ✅ 5/5 formats |
| Docker serve infra | ✅ Complete |
| Registry entry | ✅ Created |

## Live Testing Instructions

To run live API compat and benchmark tests:

```bash
# 1. Start CARLA-Air headless
cd /mnt/forge-data/shared_infra/simulators/carlaair-v0.1.7/CarlaAir-v0.1.7
./CarlaAir.sh -RenderOffScreen -carla-rpc-port=2000 &

# 2. Wait for startup
sleep 30

# 3. Run live API compat
ANIMA_SIM_CARLAAIR_BINARY_ROOT=/mnt/forge-data/shared_infra/simulators/carlaair-v0.1.7/CarlaAir-v0.1.7 \
  python scripts/check_api_compat.py --live

# 4. Run benchmarks
python scripts/benchmark_paper_profiles.py --dry-run --warmup-ticks 10 --measurement-ticks 100
```
