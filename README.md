# hummbl-compliance

Framework crosswalks mapping HUMMBL controls to NIST CSF, AI RMF, ISO 42001, EU AI Act, SOC 2, and other compliance standards.

## What This Is

The canonical mapping between HUMMBL's governance controls and major compliance frameworks. This is what `/nist-map`, `/iso-crosswalk`, and `/soc2-check` skills generate -- formalized as a maintained reference.

**Extraction status: BUILD FROM SKILLS** -- The mapping logic exists in Claude Code skills. This repo formalizes the crosswalks as structured data and provides tooling for gap analysis and remediation planning.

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

MIT — see [LICENSE](LICENSE).
