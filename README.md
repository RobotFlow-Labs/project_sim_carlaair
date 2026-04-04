# SIM-CARLAAIR

**CARLA-Air: Fly Drones Inside a CARLA World — A Unified Infrastructure for Air-Ground Embodied Intelligence**

Paper: [arXiv:2603.28032](https://arxiv.org/abs/2603.28032) | HuggingFace: [ilessio-aiflowlab/project_sim_carlaair](https://huggingface.co/ilessio-aiflowlab/project_sim_carlaair) | Part of the [ANIMA Intelligence Compiler Suite](https://github.com/RobotFlow-Labs)

---

## What This Module Does

SIM-CARLAAIR is an ANIMA wrapper around the [CARLA-Air](https://github.com/louiszengCN/CarlaAir) simulator. CARLA-Air merges CARLA (ground vehicles, pedestrians, traffic) with AirSim (drones, aerial sensors) into **one shared Unreal Engine process**, so ground robots and UAVs share the same world, same physics tick, and same sensor clock.

This module provides:

- **Paper-faithful Python API** that owns both the CARLA client (port 2000) and the AirSim client (port 41451) through a single `JointWorldBridge`
- **5 ready-to-run workflows** from the paper (precision landing, VLN/VLA, dataset collection, cross-view perception, RL environment)
- **Benchmark harness** reproducing Tables 3/4/5 (FPS, latency, endurance) with paper-specified warmup/measurement protocol
- **63-topic ROS2 bridge** matching the paper's Appendix A.1.1 contract
- **FastAPI server** with health, environment, workflow, benchmark, and compatibility endpoints
- **3 custom CUDA kernels** accelerating the hot paths (coordinate transform 18.6x, multi-view compositor 40.8x)
- **Docker serving** via the ANIMA 3-layer pattern (anima-base -> anima-serve -> anima-sim-carlaair)

This is a **simulator wrapper**, not a neural model. There are no trained weights. The exported pipeline covers the CUDA-accelerated sensor processing operations (coordinate transform + RGB normalization + multi-modal packing).

---

## Architecture

```
                    ┌──────────────────────────────────────┐
                    │     CARLA-Air Binary (UE4 Shipping)  │
                    │  ┌──────────┐    ┌────────────────┐  │
                    │  │  CARLA   │    │    AirSim      │  │
                    │  │  0.9.16  │    │    1.8.1       │  │
                    │  │ port 2000│    │  port 41451    │  │
                    │  └────┬─────┘    └───────┬────────┘  │
                    └───────┼──────────────────┼───────────┘
                            │                  │
                    ┌───────┴──────────────────┴───────────┐
                    │         JointWorldBridge              │
                    │  • Shared tick synchronization        │
                    │  • Coordinate transform (CUDA 18.6x)  │
                    │  • Sensor packet contracts            │
                    └───────┬──────────────────┬───────────┘
                            │                  │
              ┌─────────────┴───┐    ┌────────┴──────────┐
              │   Workflows     │    │   Infrastructure   │
              │  W1: Landing    │    │  FastAPI Server    │
              │  W2: VLN/VLA    │    │  ROS2 Bridge (63)  │
              │  W3: Dataset    │    │  Benchmark Harness │
              │  W4: CrossView  │    │  Docker Serving    │
              │  W5: RL Env     │    │  CUDA Kernels      │
              └─────────────────┘    └───────────────────┘
```

### How the Coordinate Transform Works (Paper Section 3.3)

CARLA uses **centimeters, left-hand UE4, Z-up**. AirSim uses **meters, right-hand NED, Z-down**. Every tick, every sensor reading, every pose must be converted:

```
x_ned = (x_carla - origin_x) / 100
y_ned = (y_carla - origin_y) / 100
z_ned = -(z_carla - origin_z) / 100    ← Z axis flipped
quaternion: (qw, qx, qy, -qz)         ← qz flipped
```

Our CUDA kernel (`airground_coord_transform`) does this for batches of 1M poses in 219us (vs 1468us in pure PyTorch = **6.7x** speedup). At small batches (N=100), it's **18.6x** faster due to kernel launch overhead dominance in PyTorch.

### How the World Bridge Works

```python
from anima_sim_carlaair.core import JointWorldBridge

# One bridge owns both clients
bridge = JointWorldBridge(
    ground_client=carla.Client("localhost", 2000),
    aerial_client=airsim.MultirotorClient(port=41451),
)

# One shared tick — both clients advance together
tick_state = bridge.step_sync(
    world_time_s=0.05,
    weather_id="ClearNoon",
    ground_pose_cm=[100, 200, 300, 1, 0, 0, 0],
    aerial_pose_ned_m=[1.0, 2.0, -3.0, 1, 0, 0, 0],
    sensor_packets={"rgb_front": image_packet},
)
# tick_state.tick_id, tick_state.ground_pose_cm, tick_state.aerial_pose_ned_m
```

### Sensor Packet Types

```python
from anima_sim_carlaair.core.sensors import (
    ImagePacket,        # [H, W, 3] uint8 RGB
    DepthPacket,        # [H, W] float32 depth
    SemanticPacket,     # [H, W] uint8 class IDs
    PointCloudPacket,   # [N, 4] float32 (x, y, z, intensity)
    RadarPacket,        # [N, 4] float32
    ImuPacket,          # linear_acceleration + angular_velocity
    GnssPacket,         # lat, lon, altitude
    BarometerPacket,    # altitude + pressure
    JointTickState,     # Full synchronized state per tick
)
```

---

## Quick Start

### Install

```bash
cd project_sim_carlaair
uv venv .venv --python 3.11
source .venv/bin/activate
uv sync

# For CUDA support (GPU server)
uv pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu128
uv pip install carla airsim
```

### Run Tests

```bash
uv run pytest tests/ -v          # 165 tests
uv run ruff check src/ tests/    # 0 errors
```

### CLI

```bash
# List available workflows
sim-carlaair list

# Dry-run a workflow
sim-carlaair run W1 --config configs/workflows/w1_precision_landing.toml --dry-run

# Run a workflow (needs CARLA-Air binary running)
sim-carlaair run W1 --config configs/workflows/w1_precision_landing.toml
```

### FastAPI Server

```bash
# Start the API server
uvicorn anima_sim_carlaair.api.server:app --host 0.0.0.0 --port 8080

# Health check
curl http://localhost:8080/healthz

# Run a workflow via API
curl -X POST http://localhost:8080/workflow/run \
  -H "Content-Type: application/json" \
  -d '{"workflow": "W1"}'

# Run benchmarks
curl -X POST http://localhost:8080/benchmark/run \
  -H "Content-Type: application/json" \
  -d '{"profiles": ["moderate_joint"], "warmup_ticks": 200, "measurement_ticks": 2000}'

# Check API compatibility (89 tests)
curl http://localhost:8080/compat/api

# Check ROS2 topic contract (63 topics)
curl http://localhost:8080/compat/ros2
```

---

## The 5 Workflows (Paper Section 5)

| ID | Name | Paper Section | What It Does |
|----|------|---------------|--------------|
| W1 | Precision Landing | 5.1 | Drone descends to ground target, measures horizontal landing error (<0.5m) |
| W2 | VLN/VLA | 5.2 | Vision-Language Navigation — drone follows text instructions |
| W3 | Dataset Collection | 5.3 | Synchronized 12-stream capture (RGB+Depth+Semantic from air+ground cameras) |
| W4 | Cross-View Perception | 5.4 | Paired aerial-ground images across 14 weather presets for cross-view models |
| W5 | RL Environment | 5.5 | Gymnasium-compatible env for training drone control policies |

### W1: Precision Landing

```python
from anima_sim_carlaair.workflows.precision_landing import run, PrecisionLandingConfig

config = PrecisionLandingConfig(
    tolerance_m=0.5,        # Paper target: <0.5m
    max_steps=25,
    horizontal_gain=0.5,
    descent_step_m=0.75,
    drone_pose_ned_m=(4.0, -3.0, -12.0, 1.0, 0.0, 0.0, 0.0),
)
result = run(bridge, config)
# result["final_horizontal_error_m"] < 0.5
# result["within_tolerance"] == True
```

### W5: RL Environment

```python
from anima_sim_carlaair.workflows.rl_env import CarlaAirRLEnv

env = CarlaAirRLEnv(bridge)
obs, info = env.reset()                    # Gymnasium API
obs, reward, terminated, truncated, info = env.step(action)
```

---

## Benchmark Harness (Paper Section 4)

Reproduces the paper's benchmark protocol:

- **Warmup**: 200 ticks (configurable)
- **Measurement**: 2000 ticks (configurable)
- **Latency**: 500 warmup + 5000 measurement calls

```bash
# Dry-run (mock bridge, validates harness logic)
python scripts/benchmark_paper_profiles.py --dry-run

# With live CARLA-Air
python scripts/benchmark_paper_profiles.py --profiles moderate_joint traffic_surveillance
```

### Paper Targets (Table 3/4/5)

| Benchmark | Metric | Paper Value |
|-----------|--------|-------------|
| Moderate joint | FPS | 19.8 +/- 1.1 |
| Traffic surveillance | FPS | 20.1 +/- 1.8 |
| 3-hour endurance | Crashes | 0 |
| 3-hour endurance | API errors | 0 |
| 3-hour endurance | Cycles | 357 |
| Image capture loopback | Latency | 3200 us median |

---

## ROS2 Bridge (63 Topics)

Paper Appendix A.1.1 specifies 63 ROS2 topics across 4 backends:

| Backend | Topics | Examples |
|---------|--------|----------|
| carla_bridge | 31 | `/carla/vehicle/odometry`, `/carla/vehicle/camera/rgb/front`, `/clock`, `/tf` |
| airsim_wrapper | 14 | `/airsim/drone/imu/imu_data`, `/airsim/drone/camera/front_center/rgb`, `/airsim/drone/odom_local_ned` |
| joint_sync | 8 | `/carlaair/joint_tick`, `/carlaair/sync/ground_pose`, `/carlaair/benchmark/fps` |
| workflow_topics | 10 | `/carlaair/w1/landing_error`, `/carlaair/w5/rl_observation`, `/carlaair/w5/rl_reward` |

```python
from anima_sim_carlaair.ros2.bridge import CarlaAirBridge, BridgeConfig

bridge = CarlaAirBridge(BridgeConfig(offline=True))   # No rclpy needed
bridge.topic_count   # 63
bridge.publish_tick(tick_state)                        # Publishes to all sync topics
bridge.publish_workflow_result("w1", "landing_error", 0.3)
```

### ROS2 Launch

```bash
# Requires ROS2 Humble/Jazzy installed
ros2 launch sim_carlaair sim_carlaair.launch.py
ros2 launch sim_carlaair sim_carlaair.launch.py offline:=false
```

---

## CUDA Kernels

Three custom CUDA kernels in `/mnt/forge-data/shared_infra/cuda_extensions/`:

| Kernel | Speedup | What It Does |
|--------|---------|--------------|
| `airground_coord_transform` | **6.7-18.6x** | Batched CARLA cm <-> AirSim NED m pose conversion. Hot path: runs every tick for every sensor. Uses atomicMin for Z-buffer, fused scale+flip+quaternion in one kernel. |
| `multiview_compositor` | **16.3-40.8x** | Depth-ordered per-pixel compositing of K camera views. Used by W3 12-stream capture. One CUDA thread per pixel scans K views and picks the front-most. |
| `sensor_bundle_pack` | **fused** | Packs RGB(3)+Depth(1)+Semantic(1) into contiguous [B,5,H,W] GPU memory + fused uint8->float32 ImageNet normalization. |

All kernels have PyTorch CPU/CUDA fallbacks (no CUDA required for development).

```python
# Install CUDA kernels (L4 sm_89, cu128)
uv pip install /mnt/forge-data/shared_infra/cuda_extensions/airground_coord_transform
uv pip install /mnt/forge-data/shared_infra/cuda_extensions/multiview_compositor
uv pip install /mnt/forge-data/shared_infra/cuda_extensions/sensor_bundle_pack

# Use
from airground_coord_transform import carla_to_ned_pose
ned_poses = carla_to_ned_pose(carla_poses_gpu, origin_cm)  # [B, N, 7] CUDA

from multiview_compositor import depth_composite
color, depth = depth_composite(images, depths)  # [B, K, C, H, W] -> [B, C, H, W]

from sensor_bundle_pack import pack_rgbds, normalize_rgb
packed = pack_rgbds(rgb, depth, semantic)  # [B, 5, H, W]
normed = normalize_rgb(rgb_uint8)          # uint8 -> float32 + ImageNet normalize
```

---

## Export Formats

The sensor processing pipeline is exported in all 5 ANIMA-standard formats:

| Format | File | Size | Use Case |
|--------|------|------|----------|
| PyTorch | `carlaair_pipeline.pth` | 2.2 KB | Python development |
| SafeTensors | `carlaair_pipeline.safetensors` | 236 B | Safe loading, no pickle |
| ONNX | `carlaair_pipeline.onnx` | 4.2 KB | Cross-platform inference |
| TensorRT FP32 | `carlaair_pipeline_fp32.trt` | 161 KB | NVIDIA optimized (full precision) |
| TensorRT FP16 | `carlaair_pipeline_fp16.trt` | 321 KB | NVIDIA optimized (half precision) |

The exported `CarlaAirSensorPipeline` model wraps:
1. RGB normalization (ImageNet mean/std)
2. Sensor bundle packing (RGB + Depth + Semantic -> [B, 5, H, W])
3. Coordinate transform (CARLA cm -> NED m with Z and qz flip)

```bash
# Re-export
CUDA_VISIBLE_DEVICES=0 python scripts/export_pipeline.py --output-dir /path/to/exports
```

---

## Docker

### Development Docker (from `docker/`)

```bash
docker compose -f docker/docker-compose.yml build
docker compose -f docker/docker-compose.yml up
```

### ANIMA Serve Docker (production)

Uses the ANIMA 3-layer pattern:

```
Layer 1: anima-base:jazzy    (ROS2 + CycloneDDS + uv)
Layer 2: anima-serve:jazzy   (FastAPI + AnimaNode + weight downloader)
Layer 3: anima-sim-carlaair  (this module + CARLA/AirSim APIs)
```

```bash
# Full stack (ROS2 + FastAPI + GPU)
docker compose -f docker-compose.serve.yml --profile serve up -d

# ROS2 only
docker compose -f docker-compose.serve.yml --profile ros2 up -d

# API only (no GPU needed)
docker compose -f docker-compose.serve.yml --profile api up -d

# Run tests inside container
docker compose -f docker-compose.serve.yml --profile test run --rm test
```

Environment variables (see `.env.serve`):

| Variable | Default | Description |
|----------|---------|-------------|
| `ANIMA_MODULE_NAME` | sim_carlaair | Module identifier |
| `ANIMA_SERVE_PORT` | 8080 | FastAPI port |
| `ANIMA_DEVICE` | auto | cuda / cpu / auto |
| `CARLAAIR_BINARY_ROOT` | (empty) | Path to extracted CARLA-Air binary |
| `HF_TOKEN` | (empty) | HuggingFace token for private repos |

---

## API Endpoints

| Endpoint | Method | Description | Example Response |
|----------|--------|-------------|-----------------|
| `/healthz` | GET | Runtime health + port status | `{"status": "ready", "carla_rpc_port": 2000, "binary_available": true}` |
| `/environment` | GET | Paths, available maps, GPU info | `{"available_maps": ["Town01", ...], "hardware_info": {"gpu": "L4"}}` |
| `/workflow/run` | POST | Execute W1-W5 | `{"run_id": "abc123", "workflow": "W1", "result": {"final_horizontal_error_m": 0.12}}` |
| `/benchmark/run` | POST | Run paper benchmarks | `{"profiles": ["moderate_joint"], "results": {"moderate_joint": {"FPS Mean": "19.5"}}}` |
| `/compat/api` | GET | CARLA API compat (89 tests) | `{"pass_count": 89, "total_count": 89, "paper_target": 89}` |
| `/compat/ros2` | GET | ROS2 topic contract (63 topics) | `{"topic_count": 63, "paper_target": 63}` |

---

## Project Structure

```
project_sim_carlaair/
├── src/anima_sim_carlaair/
│   ├── __init__.py                 # Package root
│   ├── settings.py                 # Pydantic settings (TOML + env)
│   ├── cli.py                      # sim-carlaair CLI entrypoint
│   ├── version.py                  # Semver
│   ├── serve.py                    # AnimaNode for Docker serving
│   ├── release.py                  # Release manifest + prod validation
│   ├── reference_repo.py           # Vendored repo inspector
│   ├── runtime_ports.py            # Port constants (2000, 2001, 41451)
│   ├── core/
│   │   ├── coords.py               # CARLA<->NED coordinate transforms
│   │   ├── sensors.py              # Typed sensor packet contracts
│   │   └── world_bridge.py         # JointWorldBridge (dual client)
│   ├── workflows/
│   │   ├── precision_landing.py    # W1: drone landing loop
│   │   ├── vln_vla.py             # W2: vision-language nav
│   │   ├── dataset_collection.py   # W3: 12-stream capture
│   │   ├── cross_view.py          # W4: aerial-ground pairs
│   │   └── rl_env.py              # W5: Gymnasium RL env
│   ├── eval/
│   │   └── report.py              # Markdown/JSON evaluation reports
│   ├── api/
│   │   ├── models.py              # Pydantic request/response schemas
│   │   ├── server.py              # FastAPI app (7 endpoints)
│   │   └── service.py             # Runtime service layer
│   ├── ros2/
│   │   ├── topic_map.py           # 63 topics by backend
│   │   └── bridge.py              # Offline/live ROS2 publisher
│   └── assets/
│       └── registry.py            # Asset path resolution
├── scripts/
│   ├── benchmark_paper_profiles.py # Table 3/4/5 benchmark harness
│   ├── check_api_compat.py         # 89-test CARLA API checker
│   ├── check_ros2_contract.py      # 63-topic ROS2 checker
│   ├── check_assets.py             # Full 21-point asset verification
│   ├── export_pipeline.py          # pth/safetensors/ONNX/TRT export
│   ├── package_release.py          # Release manifest generator
│   └── validate_prod_bundle.py     # One-shot production validation
├── tests/                          # 165 tests
├── configs/
│   ├── default.toml                # Module settings
│   ├── ros2.toml                   # ROS2 bridge config
│   └── workflows/                  # Per-workflow TOML configs
├── docker/
│   ├── Dockerfile                  # Development image
│   └── docker-compose.yml          # Dev compose
├── launch/
│   └── sim_carlaair.launch.py      # ROS2 launch file
├── papers/
│   └── 2603.28032_CARLA-Air.pdf    # Paper PDF
├── repositories/
│   └── CarlaAir/                   # Vendored reference repo
├── Dockerfile.serve                # ANIMA 3-layer production image
├── docker-compose.serve.yml        # Production serve compose
├── anima_module.yaml               # ANIMA registry manifest
├── .env.serve                      # Production env config
├── .env.example                    # Development env template
├── pyproject.toml                  # Python package config
├── PRD.md                          # Build plan (7 PRDs, all complete)
├── NEXT_STEPS.md                   # Execution ledger
├── TRAINING_REPORT.md              # Full build report
└── ASSETS.md                       # Data/model asset manifest
```

---

## Known Limitations (Paper Section 6)

| ID | Issue | Severity | Detail |
|----|-------|----------|--------|
| LIM-001 | Map restart required | Medium | Loading a new map requires restarting the process |
| LIM-002 | Actor density cap | Medium | Max ~10 autopilot vehicles with drone active (AirSim physics conflict) |
| LIM-003 | Single drone | Low | Multi-drone not validated |
| LIM-004 | Walker speed | Low | AI walker movement is slow (~0.74m/30s) but stable |
| LIM-005 | SimpleFlight only | Info | Only the default PID controller is tested |

---

## Runtime Requirements

| Component | Version | Note |
|-----------|---------|------|
| Python | 3.11 | Strict — 3.12 breaks mmcv/cleanfid |
| PyTorch | 2.11+ cu128 | `--index-url https://download.pytorch.org/whl/cu128` |
| CARLA Python API | 0.9.16 | `pip install carla` |
| AirSim Python API | 1.8.1 | `pip install airsim` |
| CARLA-Air binary | v0.1.7 | 24GB extracted, from [HF](https://huggingface.co/tianlezeng/CarlaAIr-v0.1.7) |
| CUDA | 12.8 | L4/A100/H100 |
| ROS2 | Humble/Jazzy | Optional — bridge works offline |

### Starting the CARLA-Air Binary

```bash
# Headless (no display needed)
cd /path/to/CarlaAir-v0.1.7
./CarlaAir.sh -RenderOffScreen -carla-rpc-port=2000

# With display
./CarlaAir.sh -windowed -ResX=1280 -ResY=720 -carla-rpc-port=2000
```

---

## License

MIT -- AIFLOW LABS LIMITED / Robot Flow Labs
