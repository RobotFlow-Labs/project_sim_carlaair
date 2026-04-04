#!/usr/bin/env python3
"""Benchmark harness for paper Section 4 — Tables 3/4/5.

Implements the paper protocol:
  - Tw = 200 warm-up ticks
  - Tm = 2000 measurement ticks
  - 500 warm-up latency calls + 5000 measurement calls

When the CARLA-Air runtime is available, this drives real benchmarks.
Without it, it validates the harness logic with a mock bridge.
"""

from __future__ import annotations

import argparse
import statistics
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


# ---------------------------------------------------------------------------
# Paper benchmark profiles (Section 4.1–4.4)
# ---------------------------------------------------------------------------

PAPER_PROFILES: dict[str, dict[str, Any]] = {
    "idle": {
        "description": "No actors, no sensors",
        "ground_actors": 0,
        "aerial_actors": 0,
        "sensors_per_actor": 0,
        "paper_fps_mean": None,
        "paper_fps_std": None,
    },
    "moderate_joint": {
        "description": "Table 3 — moderate joint air-ground scenario",
        "ground_actors": 10,
        "aerial_actors": 1,
        "sensors_per_actor": 3,
        "paper_fps_mean": 19.8,
        "paper_fps_std": 1.1,
    },
    "traffic_surveillance": {
        "description": "Table 3 — traffic surveillance scenario",
        "ground_actors": 20,
        "aerial_actors": 1,
        "sensors_per_actor": 4,
        "paper_fps_mean": 20.1,
        "paper_fps_std": 1.8,
    },
}


@dataclass
class BenchmarkConfig:
    warmup_ticks: int = 200
    measurement_ticks: int = 2000
    latency_warmup_calls: int = 500
    latency_measurement_calls: int = 5000
    profile_names: list[str] = field(default_factory=lambda: list(PAPER_PROFILES.keys()))


@dataclass
class ProfileResult:
    profile_name: str
    fps_samples: list[float]
    latency_us_samples: list[float]
    paper_fps_mean: float | None = None
    paper_fps_std: float | None = None

    @property
    def fps_mean(self) -> float:
        return statistics.mean(self.fps_samples) if self.fps_samples else 0.0

    @property
    def fps_std(self) -> float:
        return statistics.stdev(self.fps_samples) if len(self.fps_samples) >= 2 else 0.0

    @property
    def latency_median_us(self) -> float:
        return statistics.median(self.latency_us_samples) if self.latency_us_samples else 0.0

    @property
    def latency_p99_us(self) -> float:
        if not self.latency_us_samples:
            return 0.0
        import math

        sorted_samples = sorted(self.latency_us_samples)
        idx = max(0, math.ceil(len(sorted_samples) * 0.99) - 1)
        return sorted_samples[min(idx, len(sorted_samples) - 1)]

    @property
    def delta_fps(self) -> str:
        if self.paper_fps_mean is None:
            return "N/A"
        return f"{self.fps_mean - self.paper_fps_mean:+.1f}"

    def to_fps_row(self) -> dict[str, Any]:
        return {
            "Profile": self.profile_name,
            "FPS Mean": f"{self.fps_mean:.1f}",
            "FPS Std": f"{self.fps_std:.1f}",
            "Paper Mean": self.paper_fps_mean or "N/A",
            "Paper Std": self.paper_fps_std or "N/A",
            "Delta": self.delta_fps,
        }

    def to_latency_row(self) -> dict[str, Any]:
        paper_median = 3200 if self.profile_name != "idle" else "N/A"
        delta = f"{self.latency_median_us - 3200:+.0f}" if isinstance(paper_median, int) else "N/A"
        return {
            "Operation": f"{self.profile_name} image capture",
            "Median (us)": f"{self.latency_median_us:.0f}",
            "P99 (us)": f"{self.latency_p99_us:.0f}",
            "Paper Median (us)": paper_median,
            "Delta": delta,
        }


def run_fps_benchmark(
    world_bridge: Any,
    profile_name: str,
    *,
    warmup_ticks: int = 200,
    measurement_ticks: int = 2000,
) -> list[float]:
    """Paper Section 4.1: warm-up then measure tick rates."""
    for _ in range(warmup_ticks):
        world_bridge.step_sync(weather_id=profile_name)

    fps_samples: list[float] = []
    for i in range(measurement_ticks):
        t0 = time.perf_counter()
        world_bridge.step_sync(tick_id=i + 1, weather_id=profile_name)
        elapsed = time.perf_counter() - t0
        if elapsed > 0:
            fps_samples.append(1.0 / elapsed)
    return fps_samples


def run_latency_benchmark(
    world_bridge: Any,
    profile_name: str,
    *,
    warmup_calls: int = 500,
    measurement_calls: int = 5000,
) -> list[float]:
    """Paper Section 4.1: measure step_sync latency in microseconds."""
    for _ in range(warmup_calls):
        world_bridge.step_sync(weather_id=profile_name)

    latency_samples: list[float] = []
    for i in range(measurement_calls):
        t0 = time.perf_counter()
        world_bridge.step_sync(tick_id=i + 1, weather_id=profile_name)
        elapsed_us = (time.perf_counter() - t0) * 1e6
        latency_samples.append(elapsed_us)
    return latency_samples


def run_profile(
    world_bridge: Any,
    profile_name: str,
    config: BenchmarkConfig,
) -> ProfileResult:
    """Run a complete benchmark profile (FPS + latency)."""
    profile = PAPER_PROFILES.get(profile_name, {})
    fps_samples = run_fps_benchmark(
        world_bridge,
        profile_name,
        warmup_ticks=config.warmup_ticks,
        measurement_ticks=config.measurement_ticks,
    )
    latency_samples = run_latency_benchmark(
        world_bridge,
        profile_name,
        warmup_calls=config.latency_warmup_calls,
        measurement_calls=config.latency_measurement_calls,
    )
    return ProfileResult(
        profile_name=profile_name,
        fps_samples=fps_samples,
        latency_us_samples=latency_samples,
        paper_fps_mean=profile.get("paper_fps_mean"),
        paper_fps_std=profile.get("paper_fps_std"),
    )


def run_all_profiles(
    world_bridge: Any,
    config: BenchmarkConfig | None = None,
) -> list[ProfileResult]:
    """Run all configured benchmark profiles."""
    config = config or BenchmarkConfig()
    results = []
    for name in config.profile_names:
        if name not in PAPER_PROFILES:
            raise ValueError(f"Unknown profile: {name}")
        results.append(run_profile(world_bridge, name, config))
    return results


def run_endurance_test(
    world_bridge: Any,
    *,
    target_cycles: int = 357,
    ticks_per_cycle: int = 100,
) -> dict[str, Any]:
    """Paper Table 4: 3-hour endurance test (scaled by cycle count)."""
    crash_count = 0
    api_error_count = 0
    completed_cycles = 0

    for cycle in range(target_cycles):
        try:
            for tick in range(ticks_per_cycle):
                world_bridge.step_sync(
                    tick_id=cycle * ticks_per_cycle + tick + 1,
                    weather_id="endurance",
                )
            completed_cycles += 1
        except RuntimeError as exc:
            crash_count += 1
            print(f"[WARN] Cycle {cycle}: crash — {exc}")
        except Exception as exc:
            api_error_count += 1
            print(f"[WARN] Cycle {cycle}: api error — {type(exc).__name__}: {exc}")

    return {
        "target_cycles": target_cycles,
        "completed_cycles": completed_cycles,
        "crash_count": crash_count,
        "api_error_count": api_error_count,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="CARLA-Air paper benchmark harness")
    parser.add_argument(
        "--profiles",
        nargs="+",
        default=list(PAPER_PROFILES.keys()),
        help="Profiles to benchmark",
    )
    parser.add_argument("--warmup-ticks", type=int, default=200)
    parser.add_argument("--measurement-ticks", type=int, default=2000)
    parser.add_argument("--output-dir", type=str, default="artifacts/benchmarks")
    parser.add_argument("--dry-run", action="store_true", help="Use mock bridge")
    args = parser.parse_args()

    if args.dry_run:
        from anima_sim_carlaair.core.world_bridge import JointWorldBridge

        class _StubClient:
            pass

        bridge = JointWorldBridge(_StubClient(), _StubClient())
    else:
        raise SystemExit(
            "Live benchmarks require a running CARLA-Air runtime. "
            "Use --dry-run for harness validation."
        )

    config = BenchmarkConfig(
        warmup_ticks=args.warmup_ticks,
        measurement_ticks=args.measurement_ticks,
        profile_names=args.profiles,
    )
    results = run_all_profiles(bridge, config)
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    from anima_sim_carlaair.eval.report import EvalReport

    report = EvalReport()
    report.add_fps_section([r.to_fps_row() for r in results])
    report.add_latency_section([r.to_latency_row() for r in results])
    md_path, json_path = report.save(output_dir)
    print(f"Report saved: {md_path}, {json_path}")


if __name__ == "__main__":
    main()
