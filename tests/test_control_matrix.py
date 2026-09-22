"""Structural validation for the traceable control matrix (GAP-10)."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MATRIX = ROOT / "schemas" / "controls" / "control-matrix-v0.1.jsonl"
SOURCE = ROOT / "schemas" / "controls" / "control-matrix-v0.1.source.json"

REQUIRED_FIELDS = {
    "row_id",
    "control_id",
    "framework",
    "requirement_ref",
    "requirement_summary",
    "hummbl_primitive",
    "capability_owner",
    "mapping_type",
    "implementation",
    "test_ref",
    "test_result",
    "evidence_path",
    "residual_gap",
    "confidence",
    "do_not_infer",
}
VALID_MAPPING = {"full", "partial", "none", "conflict"}
VALID_STATUS = {"implemented", "partial", "absent"}


class TestControlMatrix(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = [
            json.loads(line)
            for line in MATRIX.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        cls.source = json.loads(SOURCE.read_text(encoding="utf-8"))

    def test_rows_exist(self):
        self.assertGreaterEqual(len(self.rows), 45)

    def test_row_count_matches_sidecar(self):
        self.assertEqual(len(self.rows), self.source["row_count"])

    def test_every_row_has_trace_chain_fields(self):
        for row in self.rows:
            missing = REQUIRED_FIELDS - row.keys()
            self.assertFalse(missing, f"{row.get('row_id')}: missing {missing}")

    def test_mapping_and_status_values_valid(self):
        for row in self.rows:
            self.assertIn(row["mapping_type"], VALID_MAPPING, row["row_id"])
            self.assertIn(row["implementation"]["status"], VALID_STATUS, row["row_id"])

    def test_row_ids_unique(self):
        ids = [r["row_id"] for r in self.rows]
        self.assertEqual(len(ids), len(set(ids)))

    def test_all_nine_primitives_covered(self):
        prims = {r["hummbl_primitive"] for r in self.rows}
        self.assertEqual(prims, set(self.source["primitives"]))

    def test_all_six_frameworks_covered(self):
        fws = {r["framework"] for r in self.rows}
        self.assertEqual(fws, set(self.source["frameworks"]))

    def test_gap_rows_name_an_open_gap(self):
        """Rows with mapping_type 'none' must point at a tracked residual gap."""
        for row in self.rows:
            if row["mapping_type"] == "none":
                self.assertIn("GAP-", row["residual_gap"], row["row_id"])

    def test_do_not_infer_present(self):
        for row in self.rows:
            self.assertTrue(row["do_not_infer"].strip(), row["row_id"])


if __name__ == "__main__":
    unittest.main()
