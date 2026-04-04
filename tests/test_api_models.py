"""Tests for API request/response schemas — PRD-05."""

from __future__ import annotations


from anima_sim_carlaair.api.models import (
    ApiCompatResponse,
    BenchmarkProfileName,
    BenchmarkRequest,
    BenchmarkResponse,
    EnvironmentResponse,
    HealthResponse,
    Ros2ContractResponse,
    RuntimeStatus,
    WorkflowName,
    WorkflowRunRequest,
    WorkflowRunResponse,
)


class TestHealthResponse:
    def test_default_ports(self):
        h = HealthResponse()
        assert h.carla_rpc_port == 2000
        assert h.carla_stream_port == 2001
        assert h.airsim_rpc_port == 41451

    def test_default_status_is_stopped(self):
        h = HealthResponse()
        assert h.status == RuntimeStatus.STOPPED

    def test_module_name(self):
        h = HealthResponse()
        assert h.module == "SIM-CARLAAIR"


class TestEnvironmentResponse:
    def test_default_paper_arxiv(self):
        e = EnvironmentResponse()
        assert e.paper_arxiv == "2603.28032"

    def test_maps_default_empty(self):
        e = EnvironmentResponse()
        assert e.available_maps == []

    def test_custom_maps(self):
        e = EnvironmentResponse(available_maps=["Town01", "Town10HD"])
        assert len(e.available_maps) == 2


class TestWorkflowModels:
    def test_workflow_names(self):
        assert WorkflowName.W1_PRECISION_LANDING.value == "W1"
        assert WorkflowName.W3_DATASET_COLLECTION.value == "W3"
        assert WorkflowName.W5_RL_ENV.value == "W5"

    def test_run_request(self):
        req = WorkflowRunRequest(workflow=WorkflowName.W1_PRECISION_LANDING)
        assert req.workflow == WorkflowName.W1_PRECISION_LANDING
        assert req.config_overrides == {}

    def test_run_request_with_overrides(self):
        req = WorkflowRunRequest(
            workflow=WorkflowName.W4_CROSS_VIEW,
            config_overrides={"pair_count": 10},
        )
        assert req.config_overrides["pair_count"] == 10

    def test_run_response(self):
        resp = WorkflowRunResponse(run_id="abc123", workflow="W1", status="completed")
        assert resp.run_id == "abc123"


class TestBenchmarkModels:
    def test_profile_names(self):
        assert BenchmarkProfileName.IDLE.value == "idle"
        assert BenchmarkProfileName.MODERATE_JOINT.value == "moderate_joint"

    def test_default_request(self):
        req = BenchmarkRequest()
        assert req.warmup_ticks == 200
        assert req.measurement_ticks == 2000
        assert len(req.profiles) == 3

    def test_response(self):
        resp = BenchmarkResponse(run_id="bench1", profiles=["idle"])
        assert resp.status == "submitted"


class TestCompatModels:
    def test_api_compat_paper_target(self):
        resp = ApiCompatResponse()
        assert resp.paper_target == 89

    def test_ros2_contract_paper_target(self):
        resp = Ros2ContractResponse()
        assert resp.paper_target == 63
