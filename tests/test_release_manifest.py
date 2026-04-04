"""Tests for release manifest — PRD-07."""

from __future__ import annotations

import json


from anima_sim_carlaair.release import KNOWN_LIMITATIONS, ReleaseManifest


class TestReleaseManifest:
    def test_default_module_name(self):
        m = ReleaseManifest()
        assert m.module_name == "SIM-CARLAAIR"

    def test_default_paper_arxiv(self):
        m = ReleaseManifest()
        assert m.paper_arxiv == "2603.28032"

    def test_default_ports(self):
        m = ReleaseManifest()
        assert m.runtime_ports["carla_rpc"] == 2000
        assert m.runtime_ports["carla_stream"] == 2001
        assert m.runtime_ports["airsim_rpc"] == 41451

    def test_default_workflows(self):
        m = ReleaseManifest()
        assert set(m.workflows) == {"W1", "W2", "W3", "W4", "W5"}

    def test_default_maps(self):
        m = ReleaseManifest()
        assert "Town01" in m.available_maps
        assert "Town10HD" in m.available_maps

    def test_known_limitations_included(self):
        m = ReleaseManifest()
        assert len(m.known_limitations) == len(KNOWN_LIMITATIONS)

    def test_to_json_is_valid(self):
        m = ReleaseManifest()
        j = m.to_json()
        parsed = json.loads(j)
        assert parsed["module_name"] == "SIM-CARLAAIR"
        assert len(parsed["workflows"]) == 5

    def test_to_dict_roundtrip(self):
        m = ReleaseManifest()
        d = m.to_dict()
        assert d["paper_arxiv"] == "2603.28032"
        assert "known_limitations" in d

    def test_save_creates_file(self, tmp_path):
        m = ReleaseManifest()
        path = m.save(tmp_path / "manifest.json")
        assert path.exists()
        parsed = json.loads(path.read_text())
        assert parsed["module_name"] == "SIM-CARLAAIR"


class TestKnownLimitations:
    def test_all_have_id(self):
        assert all("id" in lim for lim in KNOWN_LIMITATIONS)

    def test_all_have_severity(self):
        valid = {"low", "medium", "high", "info"}
        assert all(lim["severity"] in valid for lim in KNOWN_LIMITATIONS)

    def test_all_have_paper_ref(self):
        assert all("paper_ref" in lim for lim in KNOWN_LIMITATIONS)

    def test_at_least_three_limitations(self):
        assert len(KNOWN_LIMITATIONS) >= 3
