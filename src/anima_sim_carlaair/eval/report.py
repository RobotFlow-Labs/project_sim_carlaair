"""Markdown and JSON evaluation report writer for paper Section 4 tables."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


@dataclass
class ReportSection:
    """One section of an evaluation report (maps to one paper table)."""

    title: str
    paper_table: str
    columns: list[str]
    rows: list[dict[str, Any]]
    notes: str = ""

    def to_markdown_table(self) -> str:
        header = "| " + " | ".join(self.columns) + " |"
        sep = "| " + " | ".join("---" for _ in self.columns) + " |"
        lines = [header, sep]
        for row in self.rows:
            cells = [str(row.get(c, "")) for c in self.columns]
            lines.append("| " + " | ".join(cells) + " |")
        return "\n".join(lines)

    def to_dict(self) -> dict[str, Any]:
        return {
            "title": self.title,
            "paper_table": self.paper_table,
            "columns": self.columns,
            "rows": self.rows,
            "notes": self.notes,
        }


# Paper-reference targets from Section 4 and Appendix A.1
PAPER_TARGETS: dict[str, dict[str, Any]] = {
    "table3_fps": {
        "moderate_joint_fps": {"mean": 19.8, "std": 1.1},
        "traffic_surveillance_fps": {"mean": 20.1, "std": 1.8},
    },
    "table4_endurance": {
        "duration_hours": 3.0,
        "crash_count": 0,
        "api_error_count": 0,
        "cycles": 357,
    },
    "table5_latency": {
        "image_capture_loopback_us": 3200,
    },
    "table11_compat": {
        "carla_api_tests": {"pass": 89, "total": 89},
        "ros2_topics": 63,
    },
}


@dataclass
class EvalReport:
    """Aggregate evaluation report for the full benchmark suite."""

    module_name: str = "SIM-CARLAAIR"
    paper_arxiv: str = "2603.28032"
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    hardware_info: dict[str, Any] = field(default_factory=dict)
    sections: list[ReportSection] = field(default_factory=list)

    def add_section(self, section: ReportSection) -> None:
        self.sections.append(section)

    def add_fps_section(
        self,
        results: list[dict[str, Any]],
        *,
        notes: str = "",
    ) -> ReportSection:
        section = ReportSection(
            title="FPS Benchmark (Tables 3/4)",
            paper_table="Table 3, Table 4",
            columns=["Profile", "FPS Mean", "FPS Std", "Paper Mean", "Paper Std", "Delta"],
            rows=results,
            notes=notes,
        )
        self.add_section(section)
        return section

    def add_latency_section(
        self,
        results: list[dict[str, Any]],
        *,
        notes: str = "",
    ) -> ReportSection:
        section = ReportSection(
            title="Latency Benchmark (Table 5)",
            paper_table="Table 5",
            columns=["Operation", "Median (us)", "P99 (us)", "Paper Median (us)", "Delta"],
            rows=results,
            notes=notes,
        )
        self.add_section(section)
        return section

    def add_endurance_section(
        self,
        results: dict[str, Any],
        *,
        notes: str = "",
    ) -> ReportSection:
        section = ReportSection(
            title="Endurance Test (Table 4)",
            paper_table="Table 4",
            columns=["Metric", "Measured", "Paper Target", "Status"],
            rows=[
                {
                    "Metric": "Crash count",
                    "Measured": results.get("crash_count", "N/A"),
                    "Paper Target": 0,
                    "Status": "PASS" if results.get("crash_count", -1) == 0 else "FAIL",
                },
                {
                    "Metric": "API errors",
                    "Measured": results.get("api_error_count", "N/A"),
                    "Paper Target": 0,
                    "Status": "PASS" if results.get("api_error_count", -1) == 0 else "FAIL",
                },
                {
                    "Metric": "Cycles",
                    "Measured": results.get("cycles", "N/A"),
                    "Paper Target": 357,
                    "Status": "INFO",
                },
            ],
            notes=notes,
        )
        self.add_section(section)
        return section

    def add_compat_section(
        self,
        carla_results: dict[str, Any],
        ros2_results: dict[str, Any],
        *,
        notes: str = "",
    ) -> ReportSection:
        carla_pass = carla_results.get("pass_count", 0)
        carla_total = carla_results.get("total_count", 89)
        ros2_count = ros2_results.get("topic_count", 0)
        section = ReportSection(
            title="API / ROS2 Compatibility (Table 11)",
            paper_table="Table 11, Appendix A.1.1",
            columns=["Check", "Measured", "Paper Target", "Status"],
            rows=[
                {
                    "Check": "CARLA API tests",
                    "Measured": f"{carla_pass}/{carla_total}",
                    "Paper Target": "89/89",
                    "Status": "PASS" if carla_pass == carla_total == 89 else "PARTIAL",
                },
                {
                    "Check": "ROS2 topics",
                    "Measured": ros2_count,
                    "Paper Target": 63,
                    "Status": "PASS" if ros2_count >= 63 else "PARTIAL",
                },
            ],
            notes=notes,
        )
        self.add_section(section)
        return section

    def diff_vs_paper(self) -> list[dict[str, Any]]:
        """Produce a summary of deviations from paper-reported values."""
        diffs: list[dict[str, Any]] = []
        for section in self.sections:
            for row in section.rows:
                delta = row.get("Delta")
                status = row.get("Status")
                if delta is not None and delta != "" and delta != "N/A":
                    diffs.append(
                        {
                            "table": section.paper_table,
                            "item": row.get("Profile")
                            or row.get("Operation")
                            or row.get("Check", ""),
                            "delta": delta,
                            "status": status,
                        }
                    )
                elif status and status not in ("PASS", "INFO"):
                    diffs.append(
                        {
                            "table": section.paper_table,
                            "item": row.get("Metric") or row.get("Check", ""),
                            "delta": "N/A",
                            "status": status,
                        }
                    )
        return diffs

    def to_markdown(self) -> str:
        lines = [
            f"# Evaluation Report — {self.module_name}",
            f"> Paper: arXiv {self.paper_arxiv}",
            f"> Generated: {self.timestamp}",
            "",
        ]
        if self.hardware_info:
            lines.append("## Hardware")
            for key, val in self.hardware_info.items():
                lines.append(f"- **{key}**: {val}")
            lines.append("")

        for section in self.sections:
            lines.append(f"## {section.title}")
            lines.append(f"*Paper reference: {section.paper_table}*")
            lines.append("")
            lines.append(section.to_markdown_table())
            if section.notes:
                lines.append("")
                lines.append(f"> {section.notes}")
            lines.append("")

        diffs = self.diff_vs_paper()
        if diffs:
            lines.append("## Diff vs Paper")
            lines.append("| Table | Item | Delta | Status |")
            lines.append("| --- | --- | --- | --- |")
            for d in diffs:
                lines.append(f"| {d['table']} | {d['item']} | {d['delta']} | {d['status']} |")
            lines.append("")
        return "\n".join(lines)

    def to_dict(self) -> dict[str, Any]:
        return {
            "module_name": self.module_name,
            "paper_arxiv": self.paper_arxiv,
            "timestamp": self.timestamp,
            "hardware_info": self.hardware_info,
            "sections": [s.to_dict() for s in self.sections],
            "diff_vs_paper": self.diff_vs_paper(),
            "paper_targets": PAPER_TARGETS,
        }

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent, default=str)

    def save(self, output_dir: Path, *, prefix: str = "eval_report") -> tuple[Path, Path]:
        output_dir.mkdir(parents=True, exist_ok=True)
        md_path = output_dir / f"{prefix}.md"
        json_path = output_dir / f"{prefix}.json"
        md_path.write_text(self.to_markdown(), encoding="utf-8")
        json_path.write_text(self.to_json(), encoding="utf-8")
        return md_path, json_path
