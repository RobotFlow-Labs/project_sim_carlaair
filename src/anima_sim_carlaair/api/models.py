"""Request/response schemas for the CARLA-Air API — paper Table 10 / Section 5."""

from __future__ import annotations

from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class RuntimeStatus(str, Enum):
    READY = "ready"
    STARTING = "starting"
    STOPPED = "stopped"
    ERROR = "error"
    MISSING_BINARY = "missing_binary"


class HealthResponse(BaseModel):
    """GET /healthz response."""

    status: RuntimeStatus = RuntimeStatus.STOPPED
    module: str = "SIM-CARLAAIR"
    version: str = "0.1.0"
    carla_rpc_port: int = 2000
    carla_stream_port: int = 2001
    airsim_rpc_port: int = 41451
    binary_available: bool = False
    reference_repo_available: bool = False


class EnvironmentResponse(BaseModel):
    """GET /environment response."""

    binary_root: str | None = None
    reference_repo_root: str | None = None
    dataset_root: str | None = None
    available_maps: list[str] = Field(default_factory=list)
    paper_arxiv: str = "2603.28032"
    hardware_info: dict[str, Any] = Field(default_factory=dict)


class WorkflowName(str, Enum):
    W1_PRECISION_LANDING = "W1"
    W2_VLN_VLA = "W2"
    W3_DATASET_COLLECTION = "W3"
    W4_CROSS_VIEW = "W4"
    W5_RL_ENV = "W5"


class WorkflowRunRequest(BaseModel):
    """POST /workflow/run request."""

    workflow: WorkflowName
    config_overrides: dict[str, Any] = Field(default_factory=dict)


class WorkflowRunResponse(BaseModel):
    """POST /workflow/run response."""

    run_id: str
    workflow: str
    status: str = "submitted"
    result: dict[str, Any] = Field(default_factory=dict)


class BenchmarkProfileName(str, Enum):
    IDLE = "idle"
    MODERATE_JOINT = "moderate_joint"
    TRAFFIC_SURVEILLANCE = "traffic_surveillance"


class BenchmarkRequest(BaseModel):
    """POST /benchmark/run request."""

    profiles: list[BenchmarkProfileName] = Field(default_factory=lambda: list(BenchmarkProfileName))
    warmup_ticks: int = Field(default=200, ge=1, le=100_000)
    measurement_ticks: int = Field(default=2000, ge=1, le=1_000_000)


class BenchmarkResponse(BaseModel):
    """POST /benchmark/run response."""

    run_id: str
    profiles: list[str]
    status: str = "submitted"
    report_path: str | None = None
    results: dict[str, Any] = Field(default_factory=dict)


class ApiCompatResponse(BaseModel):
    """GET /compat/api response."""

    pass_count: int = 0
    fail_count: int = 0
    skip_count: int = 0
    total_count: int = 0
    paper_target: int = 89


class Ros2ContractResponse(BaseModel):
    """GET /compat/ros2 response."""

    topic_count: int = 0
    total_in_contract: int = 0
    paper_target: int = 63
    by_backend: dict[str, dict[str, int]] = Field(default_factory=dict)


class ErrorResponse(BaseModel):
    """Error response."""

    detail: str
    code: str = "error"
