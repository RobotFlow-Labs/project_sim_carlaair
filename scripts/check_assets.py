#!/usr/bin/env python3
"""Production asset verification — checks all runtime dependencies exist."""

from __future__ import annotations

import importlib
import sys
from pathlib import Path

BINARY_ROOT = Path("/mnt/forge-data/shared_infra/simulators/carlaair-v0.1.7/CarlaAir-v0.1.7")
PROJECT_ROOT = Path(__file__).resolve().parents[1]

CHECKS: list[tuple[str, str, Path | str]] = [
    # (name, type, path_or_module)
    ("Paper PDF", "file", PROJECT_ROOT / "papers" / "2603.28032_CARLA-Air.pdf"),
    ("Reference repo", "dir", PROJECT_ROOT / "repositories" / "CarlaAir"),
    ("Binary launcher", "file", BINARY_ROOT / "CarlaAir.sh"),
    (
        "UE4 shipping binary",
        "file",
        BINARY_ROOT / "CarlaUE4" / "Binaries" / "Linux" / "CarlaUE4-Linux-Shipping",
    ),
    ("AirSim settings", "file", BINARY_ROOT / "AirSimConfig" / "settings.json"),
    ("Example scripts", "dir", BINARY_ROOT / "examples"),
    ("Default config", "file", PROJECT_ROOT / "configs" / "default.toml"),
    ("ROS2 config", "file", PROJECT_ROOT / "configs" / "ros2.toml"),
    ("anima_module.yaml", "file", PROJECT_ROOT / "anima_module.yaml"),
    ("Dockerfile.serve", "file", PROJECT_ROOT / "Dockerfile.serve"),
    ("docker-compose.serve.yml", "file", PROJECT_ROOT / "docker-compose.serve.yml"),
    ("carla Python API", "module", "carla"),
    ("airsim Python API", "module", "airsim"),
    ("torch", "module", "torch"),
    ("fastapi", "module", "fastapi"),
    ("pydantic", "module", "pydantic"),
    (
        "Export: pth",
        "file",
        Path("/mnt/artifacts-datai/exports/project_sim_carlaair/carlaair_pipeline.pth"),
    ),
    (
        "Export: safetensors",
        "file",
        Path("/mnt/artifacts-datai/exports/project_sim_carlaair/carlaair_pipeline.safetensors"),
    ),
    (
        "Export: ONNX",
        "file",
        Path("/mnt/artifacts-datai/exports/project_sim_carlaair/carlaair_pipeline.onnx"),
    ),
    (
        "Export: TRT FP16",
        "file",
        Path("/mnt/artifacts-datai/exports/project_sim_carlaair/carlaair_pipeline_fp16.trt"),
    ),
    (
        "Export: TRT FP32",
        "file",
        Path("/mnt/artifacts-datai/exports/project_sim_carlaair/carlaair_pipeline_fp32.trt"),
    ),
]


def check_all() -> list[dict[str, str]]:
    results = []
    for name, kind, target in CHECKS:
        if kind == "file":
            path = Path(target)
            if path.is_file() and path.stat().st_size > 0:
                size = path.stat().st_size
                unit = "KB" if size < 1e6 else "MB" if size < 1e9 else "GB"
                val = size / 1024 if size < 1e6 else size / 1e6 if size < 1e9 else size / 1e9
                results.append({"name": name, "status": "OK", "detail": f"{val:.1f} {unit}"})
            elif path.is_file():
                results.append({"name": name, "status": "WARN", "detail": "Empty file"})
            else:
                results.append({"name": name, "status": "MISSING", "detail": str(path)})
        elif kind == "dir":
            path = Path(target)
            if path.is_dir():
                count = sum(1 for _ in path.rglob("*") if _.is_file())
                results.append({"name": name, "status": "OK", "detail": f"{count} files"})
            else:
                results.append({"name": name, "status": "MISSING", "detail": str(path)})
        elif kind == "module":
            try:
                mod = importlib.import_module(str(target))
                ver = getattr(mod, "__version__", "?")
                results.append({"name": name, "status": "OK", "detail": f"v{ver}"})
            except ImportError:
                results.append(
                    {"name": name, "status": "MISSING", "detail": f"pip install {target}"}
                )
    return results


def main() -> None:
    results = check_all()
    ok = sum(1 for r in results if r["status"] == "OK")
    total = len(results)
    warn = sum(1 for r in results if r["status"] == "WARN")
    missing = sum(1 for r in results if r["status"] == "MISSING")

    print("╔══════════════════════════════════════════════════════════════╗")
    print("║  SIM-CARLAAIR Asset Verification                             ║")
    print("╠══════════════════════════════════════════════════════════════╣")
    for r in results:
        icon = "✅" if r["status"] == "OK" else "⚠️" if r["status"] == "WARN" else "❌"
        print(f"║  {icon} {r['name']:30s} {r['detail']:25s} ║")
    print("╠══════════════════════════════════════════════════════════════╣")
    print(f"║  Result: {ok}/{total} OK, {warn} warnings, {missing} missing       ║")
    print("╚══════════════════════════════════════════════════════════════╝")

    sys.exit(0 if missing == 0 else 1)


if __name__ == "__main__":
    main()
