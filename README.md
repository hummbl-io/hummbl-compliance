# hummbl-compliance

Framework crosswalks mapping HUMMBL controls to NIST CSF, AI RMF, ISO 42001, EU AI Act, SOC 2, and other compliance standards.

## What This Is

The canonical mapping between HUMMBL's governance controls and major compliance frameworks. This is what `/nist-map`, `/iso-crosswalk`, and `/soc2-check` skills generate -- formalized as a maintained reference.

**Extraction status: BUILD FROM SKILLS** -- The mapping logic exists in Claude Code skills. This repo formalizes the crosswalks as structured data and provides tooling for gap analysis and remediation planning.

## Interpret a local assessment

Run from the repository root with Python 3.11 or later.

```bash
PYTHONPATH=src python -m hummbl_compliance analyze --repo .
PYTHONPATH=src python -m hummbl_compliance report --repo . --format json
```

The [local analyzer](src/hummbl_compliance/gap_analyzer.py) looks for files
and text matches. Coverage counts the local checks with a match. A gap means
the analyzer found no match. A workflow reference alone cannot establish that
the workflow ran successfully.

Assess a stable checkout. The analyzer accepts a linked checkout root and
counts a linked file only when its target is inside the checkout and outside
ignored directories. It skips directory links below the root, so a linked
directory cannot supply additional evidence. See the
[checkout tests](tests/test_compliance_tooling.py).

The [signing and review checks](docs/federal-gap-analysis-v0.1.md) (GAP-2 and
GAP-3) require evidence from the repository host. Local assessments list
`required_signed_commits` and `required_reviews` under `unassessed` in each
JSON repository record. Both are excluded from coverage and gaps, even at
100% local coverage. Check effective rules for the target branch separately
before claiming enforcement.

## Supported Frameworks

| Framework | Status | Scope |
|-----------|--------|-------|
| NIST CSF 2.0 | Mapped | Cybersecurity |
| NIST AI RMF | Mapped | AI risk management |
| ISO 27001 | Mapped | Information security |
| ISO 42001 | Mapped | AI management systems |
| EU AI Act | In progress | AI regulation |
| SOC 2 Type II | Mapped | Trust service criteria |
| CCPA/CPRA | Planned | Privacy |
| GDPR | Planned | Data protection |

## Structure

```
docs/
  methodology.md       # How crosswalks are constructed
  gap-analysis.md      # Gap analysis process
  remediation.md       # Remediation planning framework
schemas/
  crosswalks/          # Structured crosswalk data (JSON/YAML)
  controls/            # HUMMBL control catalog
src/
  hummbl_compliance/
    gap_analyzer.py      # Automated gap analysis
    report_generator.py  # Assessment report generation
    crosswalk_engine.py  # Framework-to-framework mapping
    __main__.py          # CLI: python -m hummbl_compliance
tests/
examples/
```

## License

MIT. See [LICENSE](LICENSE).
