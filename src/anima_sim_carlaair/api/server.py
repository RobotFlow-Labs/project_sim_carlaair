"""FastAPI application — CARLA-Air simulator control API."""

from __future__ import annotations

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

app = FastAPI(
    title="CARLA-Air ANIMA API",
    description="Paper-faithful CARLA-Air simulator wrapper — arXiv 2603.28032",
    version=__version__,
)

_service: SimulatorService | None = None


def get_service() -> SimulatorService:
    global _service
    if _service is None:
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
        _service = SimulatorService(settings)
    return _service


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
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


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
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.get("/compat/api", response_model=ApiCompatResponse)
def compat_api() -> ApiCompatResponse:
    """CARLA API compatibility status (paper Table 11: 89/89)."""
    import sys

    sys.path.insert(0, str(get_service().settings.project_root / "scripts"))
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
    import sys

    sys.path.insert(0, str(get_service().settings.project_root / "scripts"))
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
    return JSONResponse(
        status_code=500,
        content=ErrorResponse(detail=str(exc), code="internal_error").model_dump(),
    )
