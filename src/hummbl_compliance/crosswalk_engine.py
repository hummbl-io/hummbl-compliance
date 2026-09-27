"""Load and query framework crosswalk data.

Consumes ``crosswalk.jsonl`` files produced by hummbl-framework-crosswalks:
one JSON object per row mapping an external framework/source requirement to a
HUMMBL primitive, with explicit gap/conflict notes and ``do_not_infer``
boundaries.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class CrosswalkRow:
    """One crosswalk row: an external source requirement ↔ HUMMBL primitive."""

    row_id: str
    source_ref: str
    source_text_summary: str
    hummbl_primitive: str
    mapping_type: str  # e.g. "full", "partial", "none", "conflict"
    rationale: str = ""
    confidence: float = 0.0
    gap_or_conflict: str = ""
    receipt_id: str = ""
    do_not_infer: str = ""
    raw: dict = field(default_factory=dict, repr=False, compare=False)

    @property
    def has_gap(self) -> bool:
        return bool(self.gap_or_conflict) or self.mapping_type in ("partial", "none", "conflict")


class Crosswalk:
    """An indexed crosswalk.jsonl plus its optional source.json sidecar."""

    def __init__(self, rows: list[CrosswalkRow], source: dict | None = None, path: Path | None = None):
        self.rows = rows
        self.source = source or {}
        self.path = path
        self._by_primitive: dict[str, list[CrosswalkRow]] = {}
        self._by_source: dict[str, list[CrosswalkRow]] = {}
        for row in rows:
            self._by_primitive.setdefault(row.hummbl_primitive, []).append(row)
            self._by_source.setdefault(row.source_ref, []).append(row)

    @classmethod
    def load(cls, path: str | Path) -> Crosswalk:
        """Load a crosswalk.jsonl; pick up a sibling source.json if present."""
        path = Path(path)
        rows = []
        for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            line = line.strip()
            if not line:
                continue
            try:
                data = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path}:{lineno}: invalid JSONL row: {exc}") from exc
            rows.append(
                CrosswalkRow(
                    row_id=data.get("row_id", f"row-{lineno:04d}"),
                    source_ref=data.get("source_ref", "unknown"),
                    source_text_summary=data.get("source_text_summary", ""),
                    hummbl_primitive=data.get("hummbl_primitive", "unmapped"),
                    mapping_type=data.get("mapping_type", "unknown"),
                    rationale=data.get("rationale", ""),
                    confidence=float(data.get("confidence", 0.0)),
                    gap_or_conflict=data.get("gap_or_conflict", ""),
                    receipt_id=data.get("receipt_id", ""),
                    do_not_infer=data.get("do_not_infer", ""),
                    raw=data,
                )
            )
        source_path = path.with_name("source.json")
        source = json.loads(source_path.read_text(encoding="utf-8")) if source_path.is_file() else None
        return cls(rows, source=source, path=path)

    @property
    def framework_name(self) -> str:
        return self.source.get("framework_name", self.path.parent.parent.name if self.path else "unknown")

    def source_refs(self) -> list[str]:
        """Distinct external framework/source references in this crosswalk."""
        return sorted(self._by_source)

    def primitives(self) -> list[str]:
        return sorted(self._by_primitive)

    def for_primitive(self, primitive: str) -> list[CrosswalkRow]:
        return list(self._by_primitive.get(primitive, []))

    def mappings_for(self, source_ref: str) -> list[CrosswalkRow]:
        return list(self._by_source.get(source_ref, []))

    def gaps(self) -> list[CrosswalkRow]:
        """Rows carrying an explicit gap_or_conflict or non-full mapping."""
        return [r for r in self.rows if r.has_gap]

    def summary(self) -> dict:
        by_type: dict[str, int] = {}
        for row in self.rows:
            by_type[row.mapping_type] = by_type.get(row.mapping_type, 0) + 1
        return {
            "framework": self.framework_name,
            "rows": len(self.rows),
            "source_refs": len(self._by_source),
            "primitives": len(self._by_primitive),
            "gaps": len(self.gaps()),
            "mapping_types": by_type,
        }
