#!/usr/bin/env python3
"""Export CARLA-Air sensor processing pipeline to all formats.

pth → safetensors → ONNX → TRT FP16 → TRT FP32

The exportable model wraps the hot-path operations:
1. Air-ground coordinate transform (CARLA cm ↔ NED m)
2. Sensor bundle pack (RGB + Depth + Semantic → [B,5,H,W])
3. RGB normalization (uint8 → float32 + ImageNet mean/std)
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn


class CarlaAirSensorPipeline(nn.Module):
    """Exportable sensor processing pipeline for CARLA-Air.

    Fuses coordinate transform + multi-modal sensor packing + normalization
    into a single traceable graph for TensorRT deployment.
    """

    def __init__(self) -> None:
        super().__init__()
        # ImageNet normalization constants
        self.register_buffer("rgb_mean", torch.tensor([0.485, 0.456, 0.406]).view(1, 3, 1, 1))
        self.register_buffer("rgb_std", torch.tensor([0.229, 0.224, 0.225]).view(1, 3, 1, 1))
        # CARLA→NED scale factor (cm→m)
        self.register_buffer("scale", torch.tensor(0.01))

    def forward(
        self,
        rgb: torch.Tensor,
        depth: torch.Tensor,
        semantic: torch.Tensor,
        poses_cm: torch.Tensor,
    ) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
        """Process one tick of sensor data.

        Args:
            rgb: [B, 3, H, W] float32 RGB (0-255 range)
            depth: [B, 1, H, W] float32 depth
            semantic: [B, 1, H, W] float32 semantic labels
            poses_cm: [B, N, 7] CARLA poses (x,y,z,qw,qx,qy,qz) in cm

        Returns:
            packed: [B, 5, H, W] normalized RGB + depth + semantic
            rgb_normed: [B, 3, H, W] ImageNet-normalized RGB
            poses_ned: [B, N, 7] NED poses in meters
        """
        # Normalize RGB
        rgb_normed = (rgb / 255.0 - self.rgb_mean) / self.rgb_std

        # Pack sensor bundle
        packed = torch.cat([rgb_normed, depth, semantic], dim=1)

        # Coordinate transform: CARLA cm → NED m
        poses_ned = poses_cm.clone()
        poses_ned[..., :3] = poses_cm[..., :3] * self.scale
        poses_ned[..., 2] = -poses_ned[..., 2]  # Z flip
        poses_ned[..., 6] = -poses_cm[..., 6]  # qz flip

        return packed, rgb_normed, poses_ned


def export_pth(model: nn.Module, output_dir: Path) -> Path:
    path = output_dir / "carlaair_pipeline.pth"
    torch.save(model.state_dict(), path)
    print(f"[pth] {path} ({path.stat().st_size / 1024:.1f} KB)")
    return path


def export_safetensors(model: nn.Module, output_dir: Path) -> Path:
    from safetensors.torch import save_file

    path = output_dir / "carlaair_pipeline.safetensors"
    save_file(model.state_dict(), path)
    print(f"[safetensors] {path} ({path.stat().st_size / 1024:.1f} KB)")
    return path


def export_onnx(model: nn.Module, output_dir: Path, device: str = "cuda") -> Path:
    path = output_dir / "carlaair_pipeline.onnx"
    model = model.to(device).eval()

    B, H, W, N = 1, 256, 256, 10
    rgb = torch.randn(B, 3, H, W, device=device)
    depth = torch.randn(B, 1, H, W, device=device)
    semantic = torch.randn(B, 1, H, W, device=device)
    poses = torch.randn(B, N, 7, device=device)

    torch.onnx.export(
        model,
        (rgb, depth, semantic, poses),
        str(path),
        input_names=["rgb", "depth", "semantic", "poses_cm"],
        output_names=["packed", "rgb_normed", "poses_ned"],
        dynamic_axes={
            "rgb": {0: "batch", 2: "height", 3: "width"},
            "depth": {0: "batch", 2: "height", 3: "width"},
            "semantic": {0: "batch", 2: "height", 3: "width"},
            "poses_cm": {0: "batch", 1: "num_poses"},
            "packed": {0: "batch", 2: "height", 3: "width"},
            "rgb_normed": {0: "batch", 2: "height", 3: "width"},
            "poses_ned": {0: "batch", 1: "num_poses"},
        },
        opset_version=17,
    )

    import onnx

    onnx_model = onnx.load(str(path))
    onnx.checker.check_model(onnx_model)
    print(f"[onnx] {path} ({path.stat().st_size / 1024:.1f} KB) — verified")
    return path


def export_trt(onnx_path: Path, output_dir: Path) -> tuple[Path, Path]:
    sys.path.insert(0, str(Path("/mnt/forge-data/shared_infra/trt_toolkit")))
    from export_to_trt import export_trt as _export

    _export(str(onnx_path), str(output_dir), fp16=True, fp32=True)
    fp16_path = output_dir / f"{onnx_path.stem}_fp16.trt"
    fp32_path = output_dir / f"{onnx_path.stem}_fp32.trt"
    return fp16_path, fp32_path


def create_model_card(output_dir: Path) -> Path:
    card = output_dir / "README.md"
    card.write_text(
        """---
license: mit
tags:
- simulation
- carla
- airsim
- air-ground
- robotics
---

# SIM-CARLAAIR — Sensor Processing Pipeline

Paper: [CARLA-Air: Fly Drones Inside a CARLA World](https://arxiv.org/abs/2603.28032)

## Export Formats

| Format | File | Description |
|--------|------|-------------|
| PyTorch | `carlaair_pipeline.pth` | State dict |
| SafeTensors | `carlaair_pipeline.safetensors` | Safe serialization |
| ONNX | `carlaair_pipeline.onnx` | Cross-platform, dynamic batch |
| TensorRT FP16 | `carlaair_pipeline_fp16.trt` | NVIDIA optimized half-precision |
| TensorRT FP32 | `carlaair_pipeline_fp32.trt` | NVIDIA optimized full-precision |

## Pipeline Operations

1. **RGB Normalization**: uint8→float32 + ImageNet mean/std
2. **Sensor Bundle Pack**: RGB(3) + Depth(1) + Semantic(1) → [B, 5, H, W]
3. **Coordinate Transform**: CARLA cm (left-hand, Z-up) → AirSim NED m (right-hand, Z-down)

## CUDA Kernels (shared_infra)

| Kernel | Speedup | Operation |
|--------|---------|-----------|
| airground_coord_transform | 18.6x | Pose CARLA↔NED |
| multiview_compositor | 40.8x | Depth-ordered K-view composite |
| sensor_bundle_pack | fused | RGBDS pack + normalize |

## Paper Metrics

| Benchmark | Paper Value |
|-----------|-------------|
| Moderate joint FPS | 19.8 ± 1.1 |
| Traffic surveillance FPS | 20.1 ± 1.8 |
| 3-hour endurance | 0 crashes, 0 API errors |
| CARLA API tests | 89/89 |
| ROS2 topics | 63 |

Built with ANIMA by Robot Flow Labs
""",
        encoding="utf-8",
    )
    print(f"[card] {card}")
    return card


def main() -> None:
    parser = argparse.ArgumentParser(description="Export CARLA-Air pipeline")
    parser.add_argument(
        "--output-dir",
        type=str,
        default="/mnt/artifacts-datai/exports/project_sim_carlaair",
    )
    parser.add_argument("--device", type=str, default="cuda")
    parser.add_argument("--skip-trt", action="store_true")
    args = parser.parse_args()

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    model = CarlaAirSensorPipeline()

    print("=== CARLA-Air Pipeline Export ===\n")

    # 1. pth
    export_pth(model, output_dir)

    # 2. safetensors
    export_safetensors(model, output_dir)

    # 3. ONNX
    onnx_path = export_onnx(model, output_dir, device=args.device)

    # 4+5. TRT FP16 + FP32
    if not args.skip_trt:
        try:
            export_trt(onnx_path, output_dir)
        except Exception as exc:
            print(f"[trt] WARN: TRT export failed — {exc}")
            print("[trt] Continuing without TRT (can retry later)")
    else:
        print("[trt] Skipped (--skip-trt)")

    # Model card
    create_model_card(output_dir)

    print(f"\n=== Export complete: {output_dir} ===")
    print("Files:")
    for f in sorted(output_dir.iterdir()):
        size = f.stat().st_size
        unit = "KB" if size < 1e6 else "MB"
        val = size / 1024 if size < 1e6 else size / 1e6
        print(f"  {f.name:40s} {val:>8.1f} {unit}")


if __name__ == "__main__":
    main()
