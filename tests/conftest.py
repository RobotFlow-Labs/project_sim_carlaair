from __future__ import annotations

from pathlib import Path

import pytest

from anima_sim_carlaair.runtime_ports import PORTS
from anima_sim_carlaair.settings import load_settings


@pytest.fixture(scope="session")
def project_root() -> Path:
    return Path(__file__).resolve().parents[1]


@pytest.fixture(scope="session")
def module_settings():
    return load_settings()


@pytest.fixture(scope="session")
def reference_repo_root(project_root: Path) -> Path:
    return project_root / "repositories" / "CarlaAir"


@pytest.fixture(scope="session")
def port_map() -> dict[str, int]:
    return dict(PORTS)
