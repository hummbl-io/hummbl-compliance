"""Tests for hummbl-compliance static Cloudflare Pages site build."""

import json
from pathlib import Path


def test_build_artifacts_exist():
    root = Path(__file__).resolve().parent.parent
    public = root / "public"
    assert public.is_dir(), "public directory must exist"
    assert (public / "index.html").is_file(), "index.html must exist"
    assert (public / "_headers").is_file(), "_headers must exist"
    assert (public / "favicon.svg").is_file(), "favicon.svg must exist"
    assert (root / "wrangler.toml").is_file(), "wrangler.toml must exist"
    assert (root / ".github" / "workflows" / "deploy-pages.yml").is_file(), "deploy-pages.yml must exist"


def test_no_external_dependencies():
    root = Path(__file__).resolve().parent.parent
    html = (root / "public" / "index.html").read_text(encoding="utf-8")
    assert "<!DOCTYPE html>" in html
    assert "HUMMBL Compliance" in html
    assert "https://cdn." not in html
    assert "https://cdnjs." not in html
    assert "https://unpkg." not in html
    assert "https://cdn.jsdelivr.net" not in html
    assert "https://fonts.googleapis.com" not in html


def test_api_endpoints_validity():
    root = Path(__file__).resolve().parent.parent
    api_dir = root / "public" / "api"
    assert api_dir.is_dir(), "api directory must exist"

    # gaps.json
    with open(api_dir / "gaps.json", "r", encoding="utf-8") as f:
        gaps = json.load(f)
    assert isinstance(gaps, list)
    assert len(gaps) == 10
    for g in gaps:
        assert g["id"].startswith("GAP-")
        assert "standards" in g
        assert "remediation" in g

    # fleet_audit.json
    with open(api_dir / "fleet_audit.json", "r", encoding="utf-8") as f:
        audit = json.load(f)
    assert isinstance(audit, list)
    assert len(audit) >= 18
    for row in audit:
        assert "repo" in row
        assert "tests" in row

    # conformance_profiles.json
    with open(api_dir / "conformance_profiles.json", "r", encoding="utf-8") as f:
        profiles = json.load(f)
    assert isinstance(profiles, list)
    assert len(profiles) == 5

    # compliance_schema.json
    with open(api_dir / "compliance_schema.json", "r", encoding="utf-8") as f:
        schema = json.load(f)
    assert schema.get("title") == "HUMMBL Compliance Evidence Record"


def test_wrangler_config():
    root = Path(__file__).resolve().parent.parent
    wrangler = (root / "wrangler.toml").read_text(encoding="utf-8")
    assert 'pages_build_output_dir = "public"' in wrangler
    assert 'name = "hummbl-compliance"' in wrangler
