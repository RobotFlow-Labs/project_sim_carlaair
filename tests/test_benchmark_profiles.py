"""Tests for benchmark harness — PRD-04."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

# Ensure scripts/ is importable
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from anima_sim_carlaair.core.world_bridge import JointWorldBridge

from benchmark_paper_profiles import (
    PAPER_PROFILES,
    BenchmarkConfig,
    ProfileResult,
    run_all_profiles,
    run_endurance_test,
    run_fps_benchmark,
    run_latency_benchmark,
)


class _StubClient:
    """Minimal client stub for benchmark testing."""

    pass


@pytest.fixture()
def bridge():
    return JointWorldBridge(_StubClient(), _StubClient())


class TestPaperProfiles:
    def test_profile_registry_not_empty(self):
        assert len(PAPER_PROFILES) >= 3

    def test_moderate_joint_has_paper_values(self):
        p = PAPER_PROFILES["moderate_joint"]
        assert p["paper_fps_mean"] == pytest.approx(19.8, abs=0.01)
        assert p["paper_fps_std"] == pytest.approx(1.1, abs=0.01)

    def test_traffic_surveillance_has_paper_values(self):
        p = PAPER_PROFILES["traffic_surveillance"]
        assert p["paper_fps_mean"] == pytest.approx(20.1, abs=0.01)
        assert p["paper_fps_std"] == pytest.approx(1.8, abs=0.01)


class TestBenchmarkConfig:
    def test_default_warmup_ticks(self):
        cfg = BenchmarkConfig()
        assert cfg.warmup_ticks == 200

    def test_default_measurement_ticks(self):
        cfg = BenchmarkConfig()
        assert cfg.measurement_ticks == 2000

    def test_default_latency_calls(self):
        cfg = BenchmarkConfig()
        assert cfg.latency_measurement_calls == 5000


class TestFpsBenchmark:
    def test_returns_list_of_floats(self, bridge):
        samples = run_fps_benchmark(bridge, "idle", warmup_ticks=2, measurement_ticks=5)
        assert isinstance(samples, list)
        assert len(samples) == 5
        assert all(isinstance(s, float) for s in samples)

    def test_fps_values_are_positive(self, bridge):
        samples = run_fps_benchmark(bridge, "idle", warmup_ticks=1, measurement_ticks=3)
        assert all(s > 0 for s in samples)


class TestLatencyBenchmark:
    def test_returns_list_of_floats(self, bridge):
        samples = run_latency_benchmark(bridge, "idle", warmup_calls=2, measurement_calls=5)
        assert isinstance(samples, list)
        assert len(samples) == 5
        assert all(isinstance(s, float) for s in samples)

    def test_latency_values_are_non_negative(self, bridge):
        samples = run_latency_benchmark(bridge, "idle", warmup_calls=1, measurement_calls=3)
        assert all(s >= 0 for s in samples)


class TestProfileResult:
    def test_fps_mean_and_std(self):
        result = ProfileResult(
            profile_name="test",
            fps_samples=[20.0, 21.0, 19.0],
            latency_us_samples=[100.0, 200.0, 300.0],
            paper_fps_mean=20.0,
        )
        assert result.fps_mean == pytest.approx(20.0, abs=0.01)
        assert result.fps_std > 0

    def test_latency_median_and_p99(self):
        samples = list(range(1, 101))  # 1..100
        result = ProfileResult(
            profile_name="test",
            fps_samples=[20.0],
            latency_us_samples=[float(s) for s in samples],
        )
        assert result.latency_median_us == pytest.approx(50.5, abs=0.5)
        # P99 of [1..100] should be 99, not 100 (the max)
        assert result.latency_p99_us == pytest.approx(99.0, abs=1.0)

    def test_delta_fps_computed(self):
        result = ProfileResult(
            profile_name="test",
            fps_samples=[22.0, 22.0],
            latency_us_samples=[],
            paper_fps_mean=20.0,
        )
        assert "+2.0" in result.delta_fps

    def test_delta_fps_na_when_no_paper(self):
        result = ProfileResult(
            profile_name="test",
            fps_samples=[20.0],
            latency_us_samples=[],
            paper_fps_mean=None,
        )
        assert result.delta_fps == "N/A"

    def test_to_fps_row_has_expected_keys(self):
        result = ProfileResult(
            profile_name="idle",
            fps_samples=[20.0],
            latency_us_samples=[100.0],
        )
        row = result.to_fps_row()
        assert "Profile" in row
        assert "FPS Mean" in row
        assert "Delta" in row


class TestRunAllProfiles:
    def test_runs_all_default_profiles(self, bridge):
        config = BenchmarkConfig(
            warmup_ticks=1,
            measurement_ticks=2,
            latency_warmup_calls=1,
            latency_measurement_calls=2,
        )
        results = run_all_profiles(bridge, config)
        assert len(results) == len(PAPER_PROFILES)

    def test_raises_on_unknown_profile(self, bridge):
        config = BenchmarkConfig(profile_names=["nonexistent"])
        with pytest.raises(ValueError, match="Unknown profile"):
            run_all_profiles(bridge, config)


class TestEnduranceTest:
    def test_completes_target_cycles(self, bridge):
        result = run_endurance_test(bridge, target_cycles=5, ticks_per_cycle=3)
        assert result["completed_cycles"] == 5
        assert result["crash_count"] == 0
        assert result["api_error_count"] == 0

    def test_result_has_expected_keys(self, bridge):
        result = run_endurance_test(bridge, target_cycles=1, ticks_per_cycle=1)
        assert "target_cycles" in result
        assert "completed_cycles" in result
        assert "crash_count" in result
        assert "api_error_count" in result


class TestApiContractCount:
    def test_contract_count_matches_paper_target(self):
        from check_api_compat import get_total_api_test_count

        assert get_total_api_test_count() == 89
