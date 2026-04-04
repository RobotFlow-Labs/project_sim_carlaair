"""FastAPI application — CARLA-Air simulator control API."""

from __future__ import annotations

import logging
import sys
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse

from anima_sim_carlaair.api.models import (
    ApiCompatResponse,
    BenchmarkRequest,
    BenchmarkResponse,
    EnvironmentResponse,
    ErrorResponse,
    HealthResponse,
    Ros2ContractResponse,
    WorkflowRunRequest,
    WorkflowRunResponse,
)
from anima_sim_carlaair.api.service import SimulatorService
from anima_sim_carlaair.settings import ModuleSettings
from anima_sim_carlaair.version import __version__

logger = logging.getLogger(__name__)


def _create_service() -> SimulatorService:
    try:
        settings = ModuleSettings()
    except Exception:
        settings = ModuleSettings.model_construct(
            module_name="SIM-CARLAAIR",
            codename="SIM-CARLAAIR",
            package_name="anima_sim_carlaair",
            python_version="3.11",
            paper_arxiv="2603.28032",
        )
    # Add scripts/ to sys.path once at startup, not per-request
    scripts_dir = str(settings.project_root / "scripts") if settings.project_root else None
    if scripts_dir and scripts_dir not in sys.path:
        sys.path.insert(0, scripts_dir)
    return SimulatorService(settings)


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.service = _create_service()
    yield


app = FastAPI(
    title="CARLA-Air ANIMA API",
    description="Paper-faithful CARLA-Air simulator wrapper — arXiv 2603.28032",
    version=__version__,
    lifespan=lifespan,
)


def get_service() -> SimulatorService:
    return app.state.service


@app.get("/healthz", response_model=HealthResponse)
def healthz() -> HealthResponse:
    """Runtime health and port status."""
    return get_service().get_health()


@app.get("/environment", response_model=EnvironmentResponse)
def environment() -> EnvironmentResponse:
    """Runtime environment info: paths, maps, hardware."""
    return get_service().get_environment()


@app.post("/workflow/run", response_model=WorkflowRunResponse)
def workflow_run(request: WorkflowRunRequest) -> WorkflowRunResponse:
    """Execute a paper workflow (W1–W5)."""
    service = get_service()
    try:
        result = service.run_workflow(request.workflow.value, request.config_overrides)
        return WorkflowRunResponse(
            run_id=result["run_id"],
            workflow=result["workflow"],
            status="completed",
            result=result.get("result", {}),
        )
    except Exception:
        logger.exception("Workflow %s failed", request.workflow.value)
        raise HTTPException(status_code=500, detail="Workflow execution failed")


@app.post("/benchmark/run", response_model=BenchmarkResponse)
def benchmark_run(request: BenchmarkRequest) -> BenchmarkResponse:
    """Execute benchmark profiles (paper Section 4)."""
    service = get_service()
    try:
        result = service.run_benchmark(
            profiles=[p.value for p in request.profiles],
            warmup_ticks=request.warmup_ticks,
            measurement_ticks=request.measurement_ticks,
        )
        return BenchmarkResponse(
            run_id=result["run_id"],
            profiles=result["profiles"],
            status="completed",
            results=result.get("results", {}),
        )
    except Exception:
        logger.exception("Benchmark failed")
        raise HTTPException(status_code=500, detail="Benchmark execution failed")


@app.get("/compat/api", response_model=ApiCompatResponse)
def compat_api() -> ApiCompatResponse:
    """CARLA API compatibility status (paper Table 11: 89/89)."""
    from check_api_compat import check_contract_offline

    report = check_contract_offline()
    return ApiCompatResponse(
        pass_count=report.pass_count,
        fail_count=report.fail_count,
        skip_count=report.skip_count,
        total_count=report.total_count,
        paper_target=89,
    )


@app.get("/compat/ros2", response_model=Ros2ContractResponse)
def compat_ros2() -> Ros2ContractResponse:
    """ROS2 topic contract status (paper Table 11: 63 topics)."""
    from check_ros2_contract import check_contract_offline

    report = check_contract_offline()
    return Ros2ContractResponse(
        topic_count=report.topic_count,
        total_in_contract=report.total_in_contract,
        paper_target=63,
        by_backend=report.by_backend(),
    )


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    if isinstance(exc, HTTPException):
        return JSONResponse(
            status_code=exc.status_code,
            content=ErrorResponse(detail=exc.detail, code="http_error").model_dump(),
        )
    logger.exception("Unhandled error on %s", request.url)
    return JSONResponse(
        status_code=500,
        content=ErrorResponse(detail="Internal server error", code="internal_error").model_dump(),
    )
