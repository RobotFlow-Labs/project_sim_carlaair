"""Tests for production validation and limitation flags — PRD-07."""

from __future__ import annotations

from pathlib import Path


from anima_sim_carlaair.release import KNOWN_LIMITATIONS, ProductionValidation


class TestProductionValidation:
    def test_empty_validation(self):
        v = ProductionValidation()
        assert v.total_count == 0
        assert v.all_pass is True  # vacuously true

    def test_add_pass_check(self):
        v = ProductionValidation()
        v.add_check("test", "PASS", "ok")
        assert v.pass_count == 1
        assert v.all_pass is True

    def test_add_fail_check(self):
        v = ProductionValidation()
        v.add_check("test", "FAIL", "broken")
        assert v.all_pass is False

    def test_warn_and_skip_are_non_blocking(self):
        v = ProductionValidation()
        v.add_check("mount", "WARN", "binary missing")
        v.add_check("api", "SKIP", "offline")
        v.add_check("ros2", "PASS", "63/63")
        assert v.all_pass is True

    def test_partial_is_blocking(self):
        v = ProductionValidation()
        v.add_check("api", "PARTIAL", "80/89")
        assert v.all_pass is False

    def test_validate_mounts_missing_binary(self):
        v = ProductionValidation()
        v.validate_mounts(binary_root=None, reference_repo=Path("."))
        assert any(c["name"] == "binary_mount" and c["status"] == "WARN" for c in v.checks)

    def test_validate_mounts_reference_present(self, project_root):
        v = ProductionValidation()
        ref = project_root / "repositories" / "CarlaAir"
        v.validate_mounts(binary_root=None, reference_repo=ref)
        assert any(c["name"] == "reference_repo" and c["status"] == "PASS" for c in v.checks)

    def test_validate_api_compat_full(self):
        v = ProductionValidation()
        v.validate_api_compat(89, 89)
        assert any(c["name"] == "api_compat" and c["status"] == "PASS" for c in v.checks)

    def test_validate_api_compat_partial(self):
        v = ProductionValidation()
        v.validate_api_compat(80, 89)
        assert any(c["name"] == "api_compat" and c["status"] == "PARTIAL" for c in v.checks)

    def test_validate_ros2_contract_pass(self):
        v = ProductionValidation()
        v.validate_ros2_contract(63)
        assert any(c["name"] == "ros2_contract" and c["status"] == "PASS" for c in v.checks)

    def test_validate_ros2_contract_partial(self):
        v = ProductionValidation()
        v.validate_ros2_contract(50)
        assert any(c["name"] == "ros2_contract" and c["status"] == "PARTIAL" for c in v.checks)

    def test_validate_limitations(self):
        v = ProductionValidation()
        v.validate_limitations()
        assert any(
            c["name"] == "limitations_documented" and c["status"] == "PASS" for c in v.checks
        )

    def test_to_markdown(self):
        v = ProductionValidation()
        v.add_check("test", "PASS", "ok")
        md = v.to_markdown()
        assert "Production Validation" in md
        assert "1/1 checks pass" in md

    def test_to_dict(self):
        v = ProductionValidation()
        v.add_check("test", "PASS")
        d = v.to_dict()
        assert d["all_pass"] is True
        assert d["pass_count"] == 1


class TestLimitationsMatrix:
    def test_lim001_map_restart(self):
        lim = next(lm for lm in KNOWN_LIMITATIONS if lm["id"] == "LIM-001")
        assert "map" in lim["title"].lower()
        assert lim["severity"] == "medium"

    def test_lim002_actor_density(self):
        lim = next(lm for lm in KNOWN_LIMITATIONS if lm["id"] == "LIM-002")
        assert "actor" in lim["title"].lower() or "density" in lim["title"].lower()

    def test_lim003_single_drone(self):
        lim = next(lm for lm in KNOWN_LIMITATIONS if lm["id"] == "LIM-003")
        assert "drone" in lim["title"].lower()

    def test_all_limitations_have_detail(self):
        assert all(len(lim["detail"]) > 10 for lim in KNOWN_LIMITATIONS)

    def test_limitations_cover_paper_section_6(self):
        paper_refs = [lim["paper_ref"] for lim in KNOWN_LIMITATIONS]
        assert any("Section 6" in ref for ref in paper_refs)
