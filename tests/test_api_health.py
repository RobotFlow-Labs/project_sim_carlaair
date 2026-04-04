"""Tests for API health endpoint and service layer — PRD-05."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from anima_sim_carlaair.api.models import RuntimeStatus
from anima_sim_carlaair.api.service import SimulatorService

# Ensure scripts/ importable for compat endpoints
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))


@pytest.fixture()
def settings(module_settings):
    return module_settings


@pytest.fixture()
def service(settings):
    return SimulatorService(settings)


@pytest.fixture()
def client(settings):
    from anima_sim_carlaair.api.server import app

    app.state.service = SimulatorService(settings)
    with TestClient(app) as c:
        yield c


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


class TestHTTPIntegration:
    def test_healthz_returns_200(self, client):
        r = client.get("/healthz")
        assert r.status_code == 200
        data = r.json()
        assert data["module"] == "SIM-CARLAAIR"
        assert data["carla_rpc_port"] == 2000

    def test_environment_returns_200(self, client):
        r = client.get("/environment")
        assert r.status_code == 200
        assert r.json()["paper_arxiv"] == "2603.28032"

    def test_workflow_run_w1(self, client):
        r = client.post("/workflow/run", json={"workflow": "W1"})
        assert r.status_code == 200
        data = r.json()
        assert data["workflow"] == "W1"
        assert data["status"] == "completed"

    def test_workflow_run_invalid_returns_422(self, client):
        r = client.post("/workflow/run", json={"workflow": "INVALID"})
        assert r.status_code == 422

    def test_compat_api_returns_200(self, client):
        r = client.get("/compat/api")
        assert r.status_code == 200
        assert r.json()["paper_target"] == 89

    def test_compat_ros2_returns_200(self, client):
        r = client.get("/compat/ros2")
        assert r.status_code == 200
        assert r.json()["paper_target"] == 63

    def test_benchmark_returns_200(self, client):
        r = client.post(
            "/benchmark/run",
            json={"profiles": ["idle"], "warmup_ticks": 1, "measurement_ticks": 2},
        )
        assert r.status_code == 200
        assert r.json()["status"] == "completed"

    def test_benchmark_rejects_huge_ticks(self, client):
        r = client.post(
            "/benchmark/run",
            json={"warmup_ticks": 999_999_999},
        )
        assert r.status_code == 422
