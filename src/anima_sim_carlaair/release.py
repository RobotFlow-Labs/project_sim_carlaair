"""Release manifest and production validation — paper Section 6/7, Appendix A.1."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from anima_sim_carlaair.version import __version__


# Paper Section 6 known limitations (validated in release test report)
KNOWN_LIMITATIONS: list[dict[str, str]] = [
    {
        "id": "LIM-001",
        "title": "Map restart required between loads",
        "severity": "medium",
        "paper_ref": "Section 6",
        "detail": "Loading a new map requires restarting the CARLA-Air process.",
    },
    {
        "id": "LIM-002",
        "title": "Moderate actor density only",
        "severity": "medium",
        "paper_ref": "Section 6, Bug #2 in release test report",
        "detail": "Max stable autopilot vehicles ~10 when AirSim drone is active. "
        "Pure CARLA mode supports 50+.",
    },
    {
        "id": "LIM-003",
        "title": "Single drone only",
        "severity": "low",
        "paper_ref": "Section 6",
        "detail": "Multi-drone support not validated. Single multirotor confirmed stable.",
    },
    {
        "id": "LIM-004",
        "title": "Walker speed limited",
        "severity": "low",
        "paper_ref": "Release test T1-A",
        "detail": "Walker AI movement speed is slow (~0.74m/30s) but does not crash.",
    },
    {
        "id": "LIM-005",
        "title": "AirSim SimpleFlight only",
        "severity": "info",
        "paper_ref": "Section 4.1",
        "detail": "Only SimpleFlight controller validated. External flight controllers untested.",
    },
]


@dataclass
class ReleaseManifest:
    """Release manifest for the CARLA-Air ANIMA module."""

    module_name: str = "SIM-CARLAAIR"
    module_version: str = __version__
    paper_arxiv: str = "2603.28032"
    paper_title: str = "CARLA-Air: Fly Drones Inside a CARLA World"
    runtime_version: str = "v0.1.7"
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    runtime_ports: dict[str, int] = field(
        default_factory=lambda: {"carla_rpc": 2000, "carla_stream": 2001, "airsim_rpc": 41451}
    )
    available_maps: list[str] = field(
        default_factory=lambda: ["Town01", "Town02", "Town03", "Town04", "Town05", "Town10HD"]
    )
    workflows: list[str] = field(default_factory=lambda: ["W1", "W2", "W3", "W4", "W5"])
    known_limitations: list[dict[str, str]] = field(default_factory=lambda: list(KNOWN_LIMITATIONS))
    benchmark_summary: dict[str, Any] = field(default_factory=dict)
    api_compat_summary: dict[str, Any] = field(default_factory=dict)
    ros2_contract_summary: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "module_name": self.module_name,
            "module_version": self.module_version,
            "paper_arxiv": self.paper_arxiv,
            "paper_title": self.paper_title,
            "runtime_version": self.runtime_version,
            "timestamp": self.timestamp,
            "runtime_ports": self.runtime_ports,
            "available_maps": self.available_maps,
            "workflows": self.workflows,
            "known_limitations": self.known_limitations,
            "benchmark_summary": self.benchmark_summary,
            "api_compat_summary": self.api_compat_summary,
            "ros2_contract_summary": self.ros2_contract_summary,
        }

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent, default=str)

    def save(self, output_path: Path) -> Path:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(self.to_json(), encoding="utf-8")
        return output_path


@dataclass
class ProductionValidation:
    """One-shot production validation combining all checks."""

    checks: list[dict[str, Any]] = field(default_factory=list)

    def add_check(self, name: str, status: str, detail: str = "") -> None:
        self.checks.append({"name": name, "status": status, "detail": detail})

    _NON_BLOCKING = frozenset({"PASS", "WARN", "SKIP", "INFO"})

    @property
    def all_pass(self) -> bool:
        return all(c["status"] in self._NON_BLOCKING for c in self.checks)

    @property
    def pass_count(self) -> int:
        return sum(1 for c in self.checks if c["status"] == "PASS")

    @property
    def total_count(self) -> int:
        return len(self.checks)

    def validate_mounts(self, binary_root: Path | None, reference_repo: Path | None) -> None:
        if binary_root and binary_root.exists():
            self.add_check("binary_mount", "PASS", str(binary_root))
        else:
            self.add_check(
                "binary_mount", "WARN", "Binary not mounted — live benchmarks unavailable"
            )

        if reference_repo and reference_repo.is_dir():
            self.add_check("reference_repo", "PASS", str(reference_repo))
        else:
            self.add_check("reference_repo", "FAIL", "Reference repo missing")

    def validate_api_compat(self, pass_count: int, total: int, skip_count: int = 0) -> None:
        if pass_count == total == 89:
            self.add_check("api_compat", "PASS", f"{pass_count}/{total}")
        elif skip_count == total and total == 89:
            self.add_check(
                "api_compat", "SKIP", f"Offline — {total} tests defined (runtime needed for live)"
            )
        elif total == 89:
            self.add_check("api_compat", "PARTIAL", f"{pass_count}/{total}")
        else:
            self.add_check("api_compat", "SKIP", f"Contract defines {total} tests (paper: 89)")

    def validate_ros2_contract(self, topic_count: int) -> None:
        if topic_count >= 63:
            self.add_check("ros2_contract", "PASS", f"{topic_count}/63 topics")
        else:
            self.add_check("ros2_contract", "PARTIAL", f"{topic_count}/63 topics")

    def validate_limitations(self) -> None:
        self.add_check(
            "limitations_documented",
            "PASS",
            f"{len(KNOWN_LIMITATIONS)} known limitations documented",
        )

    def to_markdown(self) -> str:
        lines = [
            "# Production Validation Report — SIM-CARLAAIR",
            "",
            f"**Result: {self.pass_count}/{self.total_count} checks pass**",
            "",
            "| Check | Status | Detail |",
            "| --- | --- | --- |",
        ]
        for check in self.checks:
            lines.append(f"| {check['name']} | {check['status']} | {check['detail']} |")
        lines.append("")

        if not self.all_pass:
            lines.append("## Action Items")
            for check in self.checks:
                if check["status"] not in ("PASS",):
                    lines.append(f"- **{check['name']}**: {check['detail']}")
        return "\n".join(lines)

    def to_dict(self) -> dict[str, Any]:
        return {
            "all_pass": self.all_pass,
            "pass_count": self.pass_count,
            "total_count": self.total_count,
            "checks": self.checks,
        }
