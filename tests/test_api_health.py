"""Tests for API health endpoint and service layer — PRD-05."""

from __future__ import annotations

import pytest

from anima_sim_carlaair.api.models import RuntimeStatus
from anima_sim_carlaair.api.service import SimulatorService


@pytest.fixture()
def settings(module_settings):
    return module_settings


@pytest.fixture()
def service(settings):
    return SimulatorService(settings)


class TestSimulatorService:
    def test_health_returns_ports(self, service):
        health = service.get_health()
        assert health.carla_rpc_port == 2000
        assert health.carla_stream_port == 2001
        assert health.airsim_rpc_port == 41451

    def test_health_status_missing_binary(self, service):
        health = service.get_health()
        assert health.status in (RuntimeStatus.STOPPED, RuntimeStatus.MISSING_BINARY)

    def test_reference_repo_available(self, service):
        assert service.reference_repo_available is True

    def test_binary_not_available(self, service):
        # Binary is not mounted in test environment
        assert service.binary_available is False

    def test_environment_response(self, service):
        env = service.get_environment()
        assert env.paper_arxiv == "2603.28032"
        assert len(env.available_maps) > 0

    def test_run_workflow_w1(self, service):
        result = service.run_workflow("W1", {})
        assert "run_id" in result
        assert result["workflow"] == "W1"
        assert "result" in result
        assert result["result"]["workflow"] == "W1"

    def test_run_workflow_w4(self, service):
        result = service.run_workflow("W4", {})
        assert result["result"]["workflow"] == "W4"

    def test_run_workflow_unknown(self, service):
        result = service.run_workflow("W99", {})
        assert "error" in result["result"]

    def test_run_benchmark_dry(self, service):
        result = service.run_benchmark(
            profiles=["idle"],
            warmup_ticks=1,
            measurement_ticks=2,
        )
        assert "run_id" in result
        assert "idle" in result["results"]


class TestFastAPIApp:
    def test_app_imports(self):
        from anima_sim_carlaair.api.server import app

        assert app.title == "CARLA-Air ANIMA API"

    def test_healthz_endpoint_exists(self):
        from anima_sim_carlaair.api.server import app

        routes = [r.path for r in app.routes]
        assert "/healthz" in routes

    def test_workflow_endpoint_exists(self):
        from anima_sim_carlaair.api.server import app

        routes = [r.path for r in app.routes]
        assert "/workflow/run" in routes

    def test_benchmark_endpoint_exists(self):
        from anima_sim_carlaair.api.server import app

        routes = [r.path for r in app.routes]
        assert "/benchmark/run" in routes

    def test_compat_endpoints_exist(self):
        from anima_sim_carlaair.api.server import app

        routes = [r.path for r in app.routes]
        assert "/compat/api" in routes
        assert "/compat/ros2" in routes
