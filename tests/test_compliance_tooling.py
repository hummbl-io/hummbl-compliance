from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from hummbl_compliance import (
    Crosswalk,
    analyze_fleet,
    analyze_repo,
    render_json,
    render_markdown,
)

FIXTURE = ROOT / "tests" / "fixtures" / "crosswalk.jsonl"
# Real fleet crosswalk — used when the sibling checkout is present, skipped otherwise.
REAL_CROSSWALK = Path.home() / "PROJECTS" / "hummbl-framework-crosswalks" / "frameworks" / "agent-authorization" / "v0.1" / "crosswalk.jsonl"
CROSSWALK = REAL_CROSSWALK if REAL_CROSSWALK.is_file() else FIXTURE


def make_repo(root: Path, name: str, *, ci: bool = False, tests: bool = False) -> Path:
    repo = root / name
    (repo / ".git").mkdir(parents=True)
    (repo / "LICENSE").write_text("MIT\n", encoding="utf-8")
    (repo / "SECURITY.md").write_text("# Security\n", encoding="utf-8")
    (repo / "AGENTS.md").write_text("# Agents\n", encoding="utf-8")
    (repo / ".gitattributes").write_text("* text=auto\n", encoding="utf-8")
    if ci:
        wf = repo / ".github" / "workflows"
        wf.mkdir(parents=True)
        (wf / "ci.yml").write_text("name: ci\non: [push]\njobs:\n  test:\n    runs-on: [self-hosted]\n", encoding="utf-8")
        (wf / "sbom.yml").write_text("name: sbom\n# syft sbom generation\n", encoding="utf-8")
    if tests:
        (repo / "tests").mkdir()
        (repo / "tests" / "test_ok.py").write_text("def test_ok(): pass\n", encoding="utf-8")
    return repo


class TestCrosswalkEngine(unittest.TestCase):
    def test_loads_fixture_crosswalk(self):
        cw = Crosswalk.load(FIXTURE)
        self.assertEqual(len(cw.rows), 4)
        self.assertEqual(len(cw.source_refs()), 4)  # 4 distinct source frameworks

    @unittest.skipUnless(REAL_CROSSWALK.is_file(), "hummbl-framework-crosswalks checkout absent")
    def test_loads_real_crosswalk(self):
        cw = Crosswalk.load(REAL_CROSSWALK)
        self.assertGreaterEqual(len(cw.rows), 10)
        self.assertGreaterEqual(len(cw.source_refs()), 4)
        self.assertEqual(cw.framework_name, "agent-authorization")

    def test_gap_rows_and_primitives(self):
        cw = Crosswalk.load(FIXTURE)
        # fx-0001 (partial+gap), fx-0003 (partial+gap), fx-0004 (conflict+gap) have gaps; fx-0002 is full
        self.assertEqual(len(cw.gaps()), 3)
        self.assertIn("tool_contract", cw.primitives())
        self.assertEqual(len(cw.for_primitive("admission_receipt")), 2)

    def test_bad_jsonl_raises(self):
        with tempfile.TemporaryDirectory() as d:
            bad = Path(d) / "crosswalk.jsonl"
            bad.write_text('{"row_id":"ok"}\nnot json\n', encoding="utf-8")
            with self.assertRaises(ValueError):
                Crosswalk.load(bad)

    def test_summary(self):
        s = Crosswalk.load(FIXTURE).summary()
        self.assertEqual(s["rows"], 4)
        self.assertEqual(s["gaps"], 3)
        self.assertEqual(s["mapping_types"].get("full"), 1)


class TestGapAnalyzer(unittest.TestCase):
    def test_full_repo_coverage(self):
        with tempfile.TemporaryDirectory() as d:
            repo = make_repo(Path(d), "good-repo", ci=True, tests=True)
            a = analyze_repo(repo)
            present = {c.control for c in a.controls if c.present}
            for expected in ("license", "security_policy", "agent_instructions", "gitattributes", "ci_workflows", "test_suite", "sbom_in_ci"):
                self.assertIn(expected, present)

    def test_full_local_coverage_still_needs_host_evidence(self):
        with tempfile.TemporaryDirectory() as d:
            repo = make_repo(Path(d), "example", ci=True, tests=True)
            (repo / "threat-model.md").touch()
            (repo / "reproducible-build.md").touch()
            workflow = repo / ".github" / "workflows" / "release.yml"
            workflow.write_text(
                "# release, offline tests, provenance, signed commits, required reviews\n",
                encoding="utf-8",
            )
            assessment = analyze_repo(repo)

        self.assertEqual(assessment.coverage, 1.0)
        self.assertEqual(assessment.gaps, [])
        expected = ["required_signed_commits", "required_reviews"]
        self.assertEqual(assessment.unassessed, expected)
        self.assertTrue(set(expected).isdisjoint(c.control for c in assessment.controls))
        report = json.loads(render_json([assessment]))
        self.assertEqual(report["repos"][0]["unassessed"], expected)
        self.assertEqual(report["fleet"]["mean_coverage"], 1.0)
        markdown = render_markdown([assessment])
        self.assertIn("## Unassessed controls", markdown)
        self.assertIn("- example: `required_signed_commits`, `required_reviews`", markdown)

    def test_checkout_location_is_not_threat_model_evidence(self):
        with tempfile.TemporaryDirectory(prefix="threat-") as d:
            repo = make_repo(Path(d), "project")
            self.assertIn("threat_model_doc", {c.control for c in analyze_repo(repo).gaps})
            (repo / "threats").mkdir()
            (repo / "threats" / "overview.md").touch()
            self.assertNotIn("threat_model_doc", {c.control for c in analyze_repo(repo).gaps})

    def test_external_links_are_not_checkout_evidence(self):
        with tempfile.TemporaryDirectory() as d:
            repo = make_repo(Path(d), "project")
            external = Path(d) / "other"
            external.mkdir()
            (external / "notes.md").write_text("reproducible build", encoding="utf-8")
            (external / "test_other.py").touch()
            (external / "ci.yml").write_text("# syft", encoding="utf-8")
            (repo / ".github").mkdir()
            (repo / "SECURITY.md").unlink()
            try:
                (repo / "threats").symlink_to(external, target_is_directory=True)
                (repo / ".github" / "workflows").symlink_to(external, target_is_directory=True)
                (repo / "SECURITY.md").symlink_to(external / "notes.md")
            except (OSError, NotImplementedError) as exc:
                self.skipTest(f"symlinks unavailable: {exc}")
            gaps = {c.control for c in analyze_repo(repo).gaps}
            expected = {"threat_model_doc", "reproducible_build_doc", "test_suite",
                        "ci_workflows", "sbom_in_ci", "security_policy"}
            self.assertTrue(expected <= gaps, expected - gaps)

    def test_local_file_link_is_evidence(self):
        with tempfile.TemporaryDirectory() as d:
            repo = make_repo(Path(d), "project")
            (repo / "notes.md").touch()
            try:
                (repo / "threat-model.md").symlink_to("notes.md")
            except (OSError, NotImplementedError) as exc:
                self.skipTest(f"symlinks unavailable: {exc}")
            checks = {c.control: c for c in analyze_repo(repo).controls}
            self.assertEqual(checks["threat_model_doc"].evidence, ["threat-model.md"])

    def test_linked_checkout_skips_aliases_and_ignored_targets(self):
        with tempfile.TemporaryDirectory() as d:
            repo = make_repo(Path(d), "project", ci=True)
            link = Path(d) / "checkout"
            (repo / ".git" / "notes.md").touch()
            try:
                link.symlink_to(repo, target_is_directory=True)
                (repo / "again").symlink_to(repo, target_is_directory=True)
                (repo / "threat.md").symlink_to(".git/notes.md")
                (repo / "reproducible.md").symlink_to("missing.md")
            except (OSError, NotImplementedError) as exc:
                self.skipTest(f"symlinks unavailable: {exc}")
            checks = {c.control: c for c in analyze_repo(link).controls}
            self.assertTrue(checks["sbom_in_ci"].present)
            self.assertEqual(checks["security_policy"].evidence, ["SECURITY.md"])
            self.assertFalse(checks["threat_model_doc"].present)
            self.assertFalse(checks["reproducible_build_doc"].present)

    def test_sparse_repo_reports_gaps(self):
        with tempfile.TemporaryDirectory() as d:
            repo = make_repo(Path(d), "sparse-repo")
            a = analyze_repo(repo)
            gaps = {c.control for c in a.gaps}
            self.assertIn("ci_workflows", gaps)
            self.assertIn("sbom_in_ci", gaps)
            self.assertNotIn("license", gaps)
            self.assertEqual(a.unassessed, ["required_signed_commits", "required_reviews"])
            self.assertTrue(gaps.isdisjoint(a.unassessed))

    def test_non_repo_rejected(self):
        with self.assertRaises(ValueError):
            analyze_repo(Path("/nonexistent-path-xyz"))

    def test_fleet_scan(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            for i in range(5):
                make_repo(root, f"repo-{i}", ci=(i % 2 == 0), tests=True)
            assessments = analyze_fleet(root)
            self.assertEqual(len(assessments), 5)


class TestReportGenerator(unittest.TestCase):
    def _assessments(self):
        with tempfile.TemporaryDirectory() as d:
            self._tmp = d
            return [analyze_repo(make_repo(Path(d), f"r{i}", ci=i == 0, tests=True)) for i in range(3)]

    def test_json_report_shape(self):
        doc = json.loads(render_json(self._assessments(), [Crosswalk.load(CROSSWALK)]))
        self.assertEqual(doc["schema"], "hummbl-compliance.assessment.v0.1")
        self.assertEqual(doc["fleet"]["repos_assessed"], 3)
        self.assertEqual(len(doc["crosswalks"]), 1)
        self.assertIn("evidence_boundary", doc)

    def test_markdown_matrix(self):
        md = render_markdown(self._assessments())
        self.assertIn("| Repo |", md)
        self.assertIn("## Gap Detail", md)
        self.assertIn("r0", md)


class TestCli(unittest.TestCase):
    def _env(self):
        env = dict(**__import__("os").environ)
        env["PYTHONPATH"] = str(ROOT / "src")
        return env

    def test_analyze_cli(self):
        with tempfile.TemporaryDirectory() as d:
            repo = make_repo(Path(d), "cli-repo", ci=True, tests=True)
            p = subprocess.run(
                [sys.executable, "-m", "hummbl_compliance", "analyze", "--repo", str(repo)],
                capture_output=True, text=True, env=self._env(), timeout=60, check=False,
            )
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertIn("cli-repo", p.stdout)
            self.assertIn("unassessed: required_signed_commits, required_reviews", p.stdout)

    def test_current_directory_has_a_report_label(self):
        with tempfile.TemporaryDirectory() as d:
            repo = make_repo(Path(d), "named-project")
            p = subprocess.run(
                [sys.executable, "-m", "hummbl_compliance", "report", "--repo", ".", "--format", "json"],
                capture_output=True, text=True, cwd=repo, env=self._env(), timeout=60, check=True,
            )
            self.assertEqual(json.loads(p.stdout)["repos"][0]["repo"], repo.name)

    def test_fleet_cli_reports_host_checks_for_each_checkout(self):
        with tempfile.TemporaryDirectory() as d:
            make_repo(Path(d), "one")
            make_repo(Path(d), "two", ci=True)
            p = subprocess.run(
                [sys.executable, "-m", "hummbl_compliance", "fleet", "--root", d],
                capture_output=True, text=True, env=self._env(), timeout=60, check=True,
            )
            self.assertEqual(p.stdout.count("unassessed: required_signed_commits, required_reviews"), 2)

    def test_crosswalk_cli(self):
        p = subprocess.run(
            [sys.executable, "-m", "hummbl_compliance", "crosswalk", str(FIXTURE)],
            capture_output=True, text=True, env=self._env(), timeout=60, check=False,
        )
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("fixture-framework", p.stdout)
        self.assertIn("4 rows", p.stdout)


if __name__ == "__main__":
    unittest.main()
