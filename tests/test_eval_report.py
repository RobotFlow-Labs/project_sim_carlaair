"""Tests for evaluation report writer — PRD-04."""

from __future__ import annotations

import json

import pytest

from anima_sim_carlaair.eval.report import (
    PAPER_TARGETS,
    EvalReport,
    ReportSection,
)


class TestReportSection:
    def test_to_markdown_table_header_and_rows(self):
        section = ReportSection(
            title="Test",
            paper_table="Table X",
            columns=["A", "B"],
            rows=[{"A": 1, "B": 2}, {"A": 3, "B": 4}],
        )
        md = section.to_markdown_table()
        assert "| A | B |" in md
        assert "| 1 | 2 |" in md
        assert "| 3 | 4 |" in md

    def test_to_dict_roundtrip(self):
        section = ReportSection(
            title="FPS",
            paper_table="Table 3",
            columns=["Profile", "FPS"],
            rows=[{"Profile": "idle", "FPS": 60}],
            notes="test note",
        )
        d = section.to_dict()
        assert d["title"] == "FPS"
        assert d["paper_table"] == "Table 3"
        assert len(d["rows"]) == 1
        assert d["notes"] == "test note"


class TestPaperTargets:
    def test_table3_fps_present(self):
        assert "table3_fps" in PAPER_TARGETS
        t3 = PAPER_TARGETS["table3_fps"]
        assert t3["moderate_joint_fps"]["mean"] == pytest.approx(19.8)
        assert t3["traffic_surveillance_fps"]["mean"] == pytest.approx(20.1)

    def test_table4_endurance_present(self):
        assert "table4_endurance" in PAPER_TARGETS
        t4 = PAPER_TARGETS["table4_endurance"]
        assert t4["crash_count"] == 0
        assert t4["api_error_count"] == 0

    def test_table5_latency_present(self):
        assert "table5_latency" in PAPER_TARGETS
        assert PAPER_TARGETS["table5_latency"]["image_capture_loopback_us"] == 3200

    def test_table11_compat_present(self):
        assert "table11_compat" in PAPER_TARGETS
        t11 = PAPER_TARGETS["table11_compat"]
        assert t11["carla_api_tests"]["total"] == 89
        assert t11["ros2_topics"] == 63


class TestEvalReport:
    def test_empty_report_to_markdown(self):
        report = EvalReport()
        md = report.to_markdown()
        assert "Evaluation Report" in md
        assert "2603.28032" in md

    def test_add_fps_section(self):
        report = EvalReport()
        section = report.add_fps_section(
            [
                {
                    "Profile": "idle",
                    "FPS Mean": "100.0",
                    "FPS Std": "5.0",
                    "Paper Mean": "N/A",
                    "Paper Std": "N/A",
                    "Delta": "N/A",
                },
            ]
        )
        assert len(report.sections) == 1
        assert section.paper_table == "Table 3, Table 4"

    def test_add_latency_section(self):
        report = EvalReport()
        report.add_latency_section(
            [
                {
                    "Operation": "image capture",
                    "Median (us)": "3100",
                    "P99 (us)": "4500",
                    "Paper Median (us)": 3200,
                    "Delta": "-100",
                },
            ]
        )
        assert len(report.sections) == 1

    def test_add_endurance_section(self):
        report = EvalReport()
        report.add_endurance_section(
            {
                "crash_count": 0,
                "api_error_count": 0,
                "cycles": 357,
            }
        )
        assert len(report.sections) == 1
        rows = report.sections[0].rows
        assert any(r["Metric"] == "Crash count" and r["Status"] == "PASS" for r in rows)

    def test_add_compat_section(self):
        report = EvalReport()
        report.add_compat_section(
            carla_results={"pass_count": 89, "total_count": 89},
            ros2_results={"topic_count": 63},
        )
        assert len(report.sections) == 1
        rows = report.sections[0].rows
        assert any(r["Check"] == "CARLA API tests" and r["Status"] == "PASS" for r in rows)

    def test_diff_vs_paper_empty_for_passing(self):
        report = EvalReport()
        report.add_endurance_section(
            {
                "crash_count": 0,
                "api_error_count": 0,
                "cycles": 357,
            }
        )
        diffs = report.diff_vs_paper()
        # All PASS or INFO — no diffs
        assert all(d["status"] in ("PASS", "INFO") for d in diffs)

    def test_diff_vs_paper_captures_failures(self):
        report = EvalReport()
        report.add_compat_section(
            carla_results={"pass_count": 80, "total_count": 89},
            ros2_results={"topic_count": 50},
        )
        diffs = report.diff_vs_paper()
        assert any(d["status"] == "PARTIAL" for d in diffs)

    def test_to_json_is_valid(self):
        report = EvalReport()
        report.add_fps_section(
            [
                {
                    "Profile": "idle",
                    "FPS Mean": "50",
                    "FPS Std": "2",
                    "Paper Mean": "N/A",
                    "Paper Std": "N/A",
                    "Delta": "N/A",
                }
            ]
        )
        j = report.to_json()
        parsed = json.loads(j)
        assert parsed["module_name"] == "SIM-CARLAAIR"
        assert len(parsed["sections"]) == 1

    def test_to_dict_includes_paper_targets(self):
        report = EvalReport()
        d = report.to_dict()
        assert "paper_targets" in d
        assert "table3_fps" in d["paper_targets"]

    def test_save_creates_files(self, tmp_path):
        report = EvalReport()
        report.add_fps_section(
            [
                {
                    "Profile": "test",
                    "FPS Mean": "30",
                    "FPS Std": "1",
                    "Paper Mean": "N/A",
                    "Paper Std": "N/A",
                    "Delta": "N/A",
                }
            ]
        )
        md_path, json_path = report.save(tmp_path, prefix="test_report")
        assert md_path.exists()
        assert json_path.exists()
        assert "Evaluation Report" in md_path.read_text()
        parsed = json.loads(json_path.read_text())
        assert parsed["module_name"] == "SIM-CARLAAIR"

    def test_hardware_info_in_markdown(self):
        report = EvalReport(hardware_info={"GPU": "L4 23GB", "OS": "Ubuntu"})
        md = report.to_markdown()
        assert "L4 23GB" in md
        assert "Ubuntu" in md
