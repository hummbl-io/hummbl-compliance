# Contributing to hummbl-compliance

Thank you for considering contributing to hummbl-compliance. This project
formalizes HUMMBL-to-framework compliance crosswalks as structured data and
tooling. Every mapping is load-bearing — accuracy and traceability matter more
than volume.

---

## Before You Start

1. **Read the design philosophy:** Every crosswalk mapping must trace from a
   framework control identifier to a HUMMBL control with a confidence score and
   evidence source. If your contribution introduces an untraceable mapping, it
   will be rejected.
2. **Open an issue first:** For new framework crosswalks, schema changes, or
   architectural questions. Bug fixes and documentation improvements do not
   require an issue.
3. **Check existing issues:** Someone may already be working on the same thing.

---

## Development Setup

```bash
# Clone
git clone https://github.com/hummbl-io/hummbl-compliance.git
cd hummbl-compliance

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # Linux/macOS
# .venv\Scripts\activate     # Windows

# Install with test dependencies
pip install -e ".[test]"

# Run tests
python -m pytest tests/ -v --tb=short
```

> **Note:** The `src/`, `tests/`, and `examples/` directories currently contain
> only `.gitkeep` placeholders. The tooling modules described in the README
> (`gap_analyzer.py`, `report_generator.py`, `crosswalk_engine.py`) are planned
> but not yet implemented. See the ROADMAP for implementation phases.

---

## What We're Looking For

### High Priority

- **Crosswalk data** — structured JSON/YAML mappings for frameworks not yet
  covered (CCPA/CPRA, GDPR)
- **EU AI Act mappings** — completing the in-progress EU AI Act crosswalk
- **Tooling implementation** — `crosswalk_engine.py`, `gap_analyzer.py`,
  `report_generator.py` as described in the README
- **Test coverage** — tests for crosswalk data validation and gap analysis
- **Documentation** improvements (methodology, gap-analysis process,
  remediation framework)

### Medium Priority

- **New framework crosswalks** beyond the currently supported set
- **Confidence score calibration** — improving mapping accuracy metrics
- **Report templates** for different assessment audiences

### Low Priority / Likely Rejected

- **New dependencies** — almost certainly rejected. The stdlib-only constraint
  is non-negotiable.
- **Dashboards or UIs** — out of scope. This is a data and tooling library.
- **Compliance certifications or attestations** — out of scope. This repo
  produces evidence, not certifications.
- **Style-only changes** (reformatting, renaming) — unless part of a larger PR.

---

## Pull Request Process

1. **Branch naming:** `type/description` — e.g.,
   `feat/eu-ai-act-crosswalk`, `fix/nist-csf-control-id`, `docs/gap-analysis`
2. **Commit format:** Conventional Commits — `fix:`, `feat:`, `docs:`,
   `test:`, `refactor:`
3. **PR description:** Include:
   - What changed and why
   - Test plan (commands you ran)
   - Any breaking changes
4. **CI must pass:** Docs lifecycle validation and any implemented tests
5. **One concern per PR:** Do not bundle unrelated changes.

---

## Code Standards

### Python

- Python 3.11+ syntax only
- Type hints required for public functions
- Docstrings: Google style
- No `print()` statements in production code — use logging

### Crosswalk Data

- JSON or YAML format, validated against schemas in `schemas/`
- Every mapping must include: framework control ID, HUMMBL control reference,
  confidence score, evidence source
- Control identifiers must match the published framework catalog exactly

### Testing

- Every new tooling module needs tests in `tests/`
- Every new crosswalk data file needs validation tests
- Bug fixes need regression tests

---

## Crosswalk Contribution Checklist

If you're adding or modifying crosswalk mappings, verify:

- [ ] Each mapping traces from a real framework control identifier
- [ ] Each mapping references a real HUMMBL control or primitive
- [ ] Confidence scores are justified (full, partial, or none)
- [ ] Evidence source is cited (skill invocation, framework catalog, HUMMBL doc)
- [ ] No control identifiers are invented or paraphrased
- [ ] Gap analysis output distinguishes mapped / partially mapped / unmapped
- [ ] Data validates against the schema in `schemas/`

---

## Questions?

- **Technical:** Open an issue with the `question` label
- **Security:** Email security@hummbl.io (do not open public issues for security
  concerns)
- **General:** Reach out on the HUMMBL governance bus or in GitHub discussions

---

**License:** Apache 2.0. By contributing, you agree that your contributions will
be licensed under the same license.
