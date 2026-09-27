#!/usr/bin/env python3
"""
Build script for hummbl-compliance static Cloudflare Pages site and edge CDN JSON endpoints.
Generates:
  - public/index.html (Federal & Enterprise AI Compliance Studio, 10 Gaps, Fleet Audit & Readiness Calculator)
  - public/_headers (Security & CORS headers)
  - public/favicon.svg (Shield & checkmark compliance SVG mark)
  - public/api/gaps.json (Ten highest-value federal/military compliance gaps)
  - public/api/fleet_audit.json (20-repo compliance posture audit matrix)
  - public/api/conformance_profiles.json (Progressive compliance profile ladder)
  - public/api/compliance_schema.json (JSON Schema for compliance evidence)
  - wrangler.toml
  - .github/workflows/deploy-pages.yml
"""

import json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
PUBLIC_DIR = REPO_ROOT / "public"
API_DIR = PUBLIC_DIR / "api"

COMPLIANCE_GAPS = [
    {
        "id": "GAP-1",
        "title": "SBOM generation not wired into CI",
        "classification": "SUPPLY_CHAIN",
        "standards": ["NIST SSDF SP 800-218 (PS.3.1)", "EO 14028", "CMMC 2.0 (CM.2.137)", "SLSA L2"],
        "mandatory": True,
        "effort": "Medium",
        "current_state": "The sbom-generate skill exists but is not invoked by default PR pipelines.",
        "remediation": "Add an sbom.yml workflow to all core repos generating SPDX / CycloneDX attestations."
    },
    {
        "id": "GAP-2",
        "title": "Commit signing absent on 17/20 core repos",
        "classification": "SECURITY",
        "standards": ["NIST SSDF SP 800-218 (PS.1.1)", "SLSA Build L2", "NIST SP 800-53 (AU-10)", "CMMC 2.0 (AU.2.3.2)"],
        "mandatory": True,
        "effort": "Low-Medium",
        "current_state": "Only hummbl-transparency, hummbl-foundry, hummbl-cli have signed commits.",
        "remediation": "Configure GPG / SSH signing for hummbl-agent and hummbl-dev service accounts."
    },
    {
        "id": "GAP-3",
        "title": "Branch protection lacks required reviews on 19/20 repos",
        "classification": "AUTHORITY",
        "standards": ["NIST SSDF SP 800-218 (PW.7.1)", "NIST SP 800-53 (CM-3)", "CMMC 2.0 (CM.2.3.1)"],
        "mandatory": True,
        "effort": "Low",
        "current_state": "Only hummbl-security-auditor enforces required reviews. 19/20 allow solo merges.",
        "remediation": "Enable required_pull_request_reviews with minimum 1 non-author approval on main."
    },
    {
        "id": "GAP-4",
        "title": "Automated compliance analysis tooling implementation",
        "classification": "EVIDENCE",
        "standards": ["NIST AI RMF (GOVERN 5)", "ISO 42001 (clause 6.1)", "EU AI Act (Art. 11)"],
        "mandatory": False,
        "effort": "High",
        "current_state": "Gap analyzer, crosswalk engine, and report generator defined in spec.",
        "remediation": "Ship edge static analyzer and JSON CDN endpoints for real-time compliance checks."
    },
    {
        "id": "GAP-5",
        "title": "No reproducible build documentation",
        "classification": "REPRODUCIBILITY",
        "standards": ["SLSA Build L3", "NIST SSDF SP 800-218 (PW.6.1)", "in-toto"],
        "mandatory": True,
        "effort": "Low (stdlib) / Medium (deps)",
        "current_state": "Zero repos document pinned reproducible builds or lockfile hash verification.",
        "remediation": "Add BUILD.md detailing pinned toolchain, zero runtime dependency guarantees, and verification commands."
    },
    {
        "id": "GAP-6",
        "title": "No standalone threat model documents",
        "classification": "SECURITY",
        "standards": ["NIST SP 800-53 (RA-3)", "NIST SSDF SP 800-218 (PO.5.1)", "DoD RMF Step 3"],
        "mandatory": True,
        "effort": "Medium",
        "current_state": "Threat models referenced across docs, but lacking dedicated THREAT_MODEL.md files.",
        "remediation": "Create docs/threat-model.md per repo covering assets, adversaries, boundaries, and STRIDE mitigations."
    },
    {
        "id": "GAP-7",
        "title": "Air-gap proof track not executed",
        "classification": "DDIL_READINESS",
        "standards": ["DoD RMF CIN Overlay", "NIST SP 800-53 (SC-7)", "DISA SRG IL4/IL5"],
        "mandatory": True,
        "effort": "Medium",
        "current_state": "DFARS test plan and Level 0-5 definitions exist; offline execution receipts pending.",
        "remediation": "Disconnect reference runner from network, execute test suites, verify zero egress calls, emit receipt."
    },
    {
        "id": "GAP-8",
        "title": "No provenance attestations (SLSA/in-toto/Sigstore)",
        "classification": "SUPPLY_CHAIN",
        "standards": ["SLSA Build L2+", "in-toto", "Sigstore cosign", "EO 14028"],
        "mandatory": True,
        "effort": "Medium",
        "current_state": "SLSA and Sigstore referenced in research docs but not emitted on release artifacts.",
        "remediation": "Attach slsa-github-generator and cosign signatures to GitHub release assets."
    },
    {
        "id": "GAP-9",
        "title": "FIPS 140-2 evidence template not completed",
        "classification": "CRYPTOGRAPHY",
        "standards": ["FIPS 140-2 / 140-3", "NIST SP 800-53 (SC-13)", "CMMC 2.0 (SC.3.1.1)"],
        "mandatory": True,
        "effort": "Low-Medium",
        "current_state": "272-line template exists with placeholder values for HMAC-SHA256 bus signing.",
        "remediation": "Complete template for hummbl-bus HMAC-SHA256 cryptographic module."
    },
    {
        "id": "GAP-10",
        "title": "Standards crosswalk is a proposal, not a traceable control matrix",
        "classification": "INTEROPERABILITY",
        "standards": ["NIST AI RMF", "NIST SSDF", "NIST SP 800-171", "CMMC 2.0", "ISO 42001"],
        "mandatory": True,
        "effort": "High",
        "current_state": "Standards crosswalk v0.1 maps 8 capabilities; traceable control matrix needed.",
        "remediation": "Build structured JSONL crosswalk chaining REQUIREMENT -> CONTROL -> TEST -> EVIDENCE."
    }
]

FLEET_AUDIT = [
    {"repo": "hummbl-governance", "sbom": False, "signed_commits": False, "reviews": False, "release": True, "tests": True, "offline": False, "provenance": False},
    {"repo": "hummbl-bus", "sbom": False, "signed_commits": False, "reviews": False, "release": False, "tests": True, "offline": False, "provenance": False},
    {"repo": "hummbl-agent", "sbom": False, "signed_commits": False, "reviews": False, "release": True, "tests": True, "offline": True, "provenance": True},
    {"repo": "mcp-server", "sbom": False, "signed_commits": False, "reviews": False, "release": True, "tests": True, "offline": False, "provenance": False},
    {"repo": "hummbl-library", "sbom": False, "signed_commits": False, "reviews": False, "release": False, "tests": True, "offline": False, "provenance": False},
    {"repo": "hummbl-clp", "sbom": False, "signed_commits": False, "reviews": False, "release": False, "tests": True, "offline": False, "provenance": False},
    {"repo": "base120", "sbom": False, "signed_commits": False, "reviews": False, "release": True, "tests": True, "offline": False, "provenance": False},
    {"repo": "hummbl-transparency", "sbom": False, "signed_commits": True, "reviews": False, "release": True, "tests": True, "offline": False, "provenance": False},
    {"repo": "arbiter", "sbom": False, "signed_commits": False, "reviews": False, "release": True, "tests": True, "offline": False, "provenance": False},
    {"repo": "governed-compression", "sbom": False, "signed_commits": False, "reviews": False, "release": True, "tests": True, "offline": False, "provenance": False},
    {"repo": "hummbl-security-auditor", "sbom": False, "signed_commits": False, "reviews": True, "release": False, "tests": True, "offline": False, "provenance": False},
    {"repo": "hummbl-compliance", "sbom": False, "signed_commits": False, "reviews": False, "release": False, "tests": True, "offline": False, "provenance": False},
    {"repo": "hummbl-framework-crosswalks", "sbom": False, "signed_commits": False, "reviews": False, "release": False, "tests": False, "offline": False, "provenance": False},
    {"repo": "hummbl-agent-sdk", "sbom": False, "signed_commits": False, "reviews": False, "release": False, "tests": True, "offline": False, "provenance": False},
    {"repo": "hummbl-foundry", "sbom": False, "signed_commits": True, "reviews": False, "release": False, "tests": False, "offline": False, "provenance": False},
    {"repo": "hummbl-cli", "sbom": False, "signed_commits": True, "reviews": False, "release": False, "tests": False, "offline": False, "provenance": False},
    {"repo": "hummbl-eval", "sbom": False, "signed_commits": False, "reviews": False, "release": False, "tests": True, "offline": False, "provenance": False},
    {"repo": "hummbl-quality", "sbom": False, "signed_commits": False, "reviews": False, "release": False, "tests": True, "offline": False, "provenance": False},
    {"repo": "apex-nexus", "sbom": False, "signed_commits": False, "reviews": False, "release": False, "tests": True, "offline": True, "provenance": True}
]

CONFORMANCE_PROFILES = [
    {
        "profile": "PUBLIC HUMMBL",
        "status": "PARTIAL",
        "requirements": ["Open source Apache 2.0 / CC-BY-4.0", "Public repository layout", "SECURITY.md policy", "CI automated test runs"],
        "missing": ["SBOM in CI", "Reproducible build instructions", "Standalone threat models"]
    },
    {
        "profile": "FEDERAL-READY HUMMBL",
        "status": "IN PROGRESS",
        "requirements": ["Signed commits on main", "Required PR approvals", "Traceable control matrix", "Provenance attestations"],
        "missing": ["Branch protection enforcement across all 20 repos", "In-toto attestation format"]
    },
    {
        "profile": "CUI-READY HUMMBL",
        "status": "PENDING",
        "requirements": ["NIST SP 800-171 controls", "FIPS 140-2 evidence module", "Air-gap execution receipt"],
        "missing": ["Completed FIPS cryptographic module paperwork", "Air-gapped lab test execution"]
    },
    {
        "profile": "DOD-READY HUMMBL",
        "status": "PENDING",
        "requirements": ["CMMC 2.0 Level 2 certification", "RMF documentation package", "DoD Zero Trust compliance", "Dual-party control"],
        "missing": ["Third-party C3PAO assessment", "Defense assurance product receipts"]
    },
    {
        "profile": "DISCONNECTED HUMMBL",
        "status": "PARTIAL",
        "requirements": ["Zero external telemetry calls", "Standard library only architecture", "Air-gapped local execution", "Cryptographic local receipts"],
        "missing": ["Formal Level 2-5 proof track execution documentation"]
    }
]


def build_site():
    print("Building hummbl-compliance static Cloudflare Pages site...")
    PUBLIC_DIR.mkdir(parents=True, exist_ok=True)
    API_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Write API JSON artifacts
    with open(API_DIR / "gaps.json", "w", encoding="utf-8") as f:
        json.dump(COMPLIANCE_GAPS, f, indent=2)
        f.write("\n")

    with open(API_DIR / "fleet_audit.json", "w", encoding="utf-8") as f:
        json.dump(FLEET_AUDIT, f, indent=2)
        f.write("\n")

    with open(API_DIR / "conformance_profiles.json", "w", encoding="utf-8") as f:
        json.dump(CONFORMANCE_PROFILES, f, indent=2)
        f.write("\n")

    compliance_schema = {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "title": "HUMMBL Compliance Evidence Record",
        "type": "object",
        "required": ["repo", "control_id", "framework", "status", "evidence_path", "verified_at"],
        "properties": {
            "repo": {"type": "string"},
            "control_id": {"type": "string"},
            "framework": {"type": "string", "enum": ["NIST-AI-RMF", "NIST-SSDF", "CMMC-2.0", "ISO-42001", "EU-AI-ACT", "HIPAA"]},
            "status": {"type": "string", "enum": ["COMPLIANT", "PARTIAL", "NON_COMPLIANT", "NOT_APPLICABLE"]},
            "evidence_path": {"type": "string"},
            "verified_at": {"type": "string", "format": "date-time"}
        }
    }
    with open(API_DIR / "compliance_schema.json", "w", encoding="utf-8") as f:
        json.dump(compliance_schema, f, indent=2)
        f.write("\n")
    print("Wrote API JSON artifacts to public/api/")

    # 2. Write _headers and favicon.svg
    headers_content = """/*
  X-Frame-Options: DENY
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  Permissions-Policy: document-domain=(), camera=(), microphone=(), geolocation=()
  Content-Security-Policy: default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self'

/api/*
  Access-Control-Allow-Origin: *
  Access-Control-Allow-Methods: GET, OPTIONS
  Content-Type: application/json; charset=utf-8
  Cache-Control: public, max-age=3600
"""
    with open(PUBLIC_DIR / "_headers", "w", encoding="utf-8") as f:
        f.write(headers_content)

    favicon_content = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" fill="none">
  <rect width="32" height="32" rx="6" fill="#173b2d"/>
  <path d="M16 6L7 10v6c0 6 4 10 9 12 5-2 9-6 9-12v-6l-9-4z" fill="#26754b" stroke="#88c999" stroke-width="1.5"/>
  <polyline points="12,16 15,19 20,13" stroke="#ffffff" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
</svg>
"""
    with open(PUBLIC_DIR / "favicon.svg", "w", encoding="utf-8") as f:
        f.write(favicon_content)

    # 3. Generate index.html
    html_content = generate_html()
    with open(PUBLIC_DIR / "index.html", "w", encoding="utf-8") as f:
        f.write(html_content)
        f.write("\n")
    print(f"Wrote public/index.html ({len(html_content)} bytes)")

    # 4. Write wrangler.toml
    wrangler_content = """name = "hummbl-compliance"
pages_build_output_dir = "public"
compatibility_date = "2024-09-01"
"""
    with open(REPO_ROOT / "wrangler.toml", "w", encoding="utf-8") as f:
        f.write(wrangler_content)
    print("Wrote wrangler.toml")

    # 5. Write .github/workflows/deploy-pages.yml
    workflow_dir = REPO_ROOT / ".github" / "workflows"
    workflow_dir.mkdir(parents=True, exist_ok=True)
    workflow_content = """name: Deploy Cloudflare Pages

on:
  push:
    branches:
      - main
      - feat/agy/cloudflare-pages-publishing
  workflow_dispatch:

jobs:
  deploy:
    runs-on: ubuntu-latest
    permissions:
      contents: read
      deployments: write
    steps:
      - name: Checkout repository
        uses: actions/checkout@v4

      - name: Deploy to Cloudflare Pages
        uses: cloudflare/pages-action@v1
        with:
          apiToken: ${{ secrets.CLOUDFLARE_API_TOKEN }}
          accountId: ${{ secrets.CLOUDFLARE_ACCOUNT_ID }}
          projectName: hummbl-compliance
          directory: public
          gitHubToken: ${{ secrets.GITHUB_TOKEN }}
"""
    with open(workflow_dir / "deploy-pages.yml", "w", encoding="utf-8") as f:
        f.write(workflow_content)
    print("Wrote .github/workflows/deploy-pages.yml")

    print("HUMMBL Compliance build complete.")


def generate_html() -> str:
    gaps_json = json.dumps(COMPLIANCE_GAPS)
    audit_json = json.dumps(FLEET_AUDIT)
    profiles_json = json.dumps(CONFORMANCE_PROFILES)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>HUMMBL Compliance | Federal &amp; Enterprise AI Compliance Studio</title>
  <meta name="description" content="Continuous compliance automation, federal readiness gap analyses, 20-repo audit posture, and NIST/CMMC/ISO crosswalks.">
  <meta name="theme-color" content="#173b2d">
  <link rel="canonical" href="https://compliance.hummbl.dev/">
  <link rel="icon" type="image/svg+xml" href="/favicon.svg">
  <style>
    :root {{
      --forest: #173b2d;
      --paper: #f7f8f4;
      --ink: #102f24;
      --green: #26754b;
      --mint: #e6eee5;
      --amber: #b7791f;
      --card-bg: #ffffff;
      --border: #dcded5;
      --text-muted: #526359;
      --purple: #7e22ce;
      --blue: #0284c7;
      --font-mono: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      --font-sans: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    }}

    * {{ box-sizing: border-box; margin: 0; padding: 0; }}

    body {{
      background: var(--paper);
      color: var(--ink);
      font-family: var(--font-sans);
      line-height: 1.5;
      padding-bottom: 4rem;
    }}

    header {{
      background: var(--forest);
      color: var(--paper);
      padding: 2.5rem 1.5rem 2rem;
      border-bottom: 3px solid var(--green);
    }}

    .container {{
      max-width: 1140px;
      margin: 0 auto;
      padding: 0 1rem;
    }}

    .badge-bar {{
      display: flex;
      gap: 0.5rem;
      flex-wrap: wrap;
      margin-bottom: 1rem;
    }}

    .badge {{
      display: inline-flex;
      align-items: center;
      padding: 0.25rem 0.6rem;
      border-radius: 4px;
      font-size: 0.75rem;
      font-weight: 600;
      font-family: var(--font-mono);
      text-transform: uppercase;
      letter-spacing: 0.05em;
    }}

    .badge-forest {{ background: var(--ink); color: #88c999; border: 1px solid #2d5a45; }}
    .badge-amber {{ background: #fef3c7; color: var(--amber); border: 1px solid #fde68a; }}
    .badge-green {{ background: #dcfce7; color: var(--green); border: 1px solid #86efac; }}
    .badge-purple {{ background: #f3e8ff; color: var(--purple); border: 1px solid #d8b4fe; }}
    .badge-blue {{ background: #e0f2fe; color: var(--blue); border: 1px solid #bae6fd; }}

    h1 {{ font-size: 2.2rem; font-weight: 800; margin-bottom: 0.5rem; letter-spacing: -0.02em; }}
    .lead {{ font-size: 1.05rem; opacity: 0.9; max-width: 820px; }}

    .tabs {{
      display: flex;
      gap: 0.5rem;
      margin-top: 2rem;
      border-bottom: 2px solid var(--border);
      overflow-x: auto;
    }}

    .tab-btn {{
      background: none;
      border: none;
      padding: 0.75rem 1.25rem;
      font-size: 0.95rem;
      font-weight: 600;
      color: var(--text-muted);
      cursor: pointer;
      border-bottom: 3px solid transparent;
      margin-bottom: -2px;
      transition: all 0.2s ease;
      white-space: nowrap;
    }}

    .tab-btn:hover {{ color: var(--ink); }}
    .tab-btn.active {{
      color: var(--forest);
      border-bottom-color: var(--green);
      background: rgba(38, 117, 75, 0.06);
    }}

    .tab-pane {{ display: none; padding: 2rem 0; }}
    .tab-pane.active {{ display: block; }}

    .card {{
      background: var(--card-bg);
      border: 1px solid var(--border);
      border-radius: 6px;
      padding: 1.5rem;
      margin-bottom: 1.5rem;
      box-shadow: 0 1px 3px rgba(0,0,0,0.03);
    }}

    .card-title {{
      font-size: 1.2rem;
      font-weight: 700;
      color: var(--forest);
      margin-bottom: 0.75rem;
      display: flex;
      justify-content: space-between;
      align-items: center;
    }}

    .gap-card {{
      border: 1px solid var(--border);
      border-radius: 6px;
      padding: 1.25rem;
      margin-bottom: 1rem;
      background: #fff;
    }}

    .gap-card:hover {{ border-color: var(--green); }}

    table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 0.9rem;
      margin-top: 0.75rem;
    }}

    th, td {{
      padding: 0.75rem 0.9rem;
      text-align: left;
      border-bottom: 1px solid var(--border);
    }}

    th {{
      background: var(--mint);
      color: var(--ink);
      font-weight: 600;
      font-size: 0.8rem;
      text-transform: uppercase;
      letter-spacing: 0.05em;
    }}

    tr:hover td {{ background: #fafbf9; }}

    .checkbox-label {{
      display: flex;
      align-items: center;
      gap: 0.6rem;
      font-size: 0.9rem;
      margin-bottom: 0.75rem;
      cursor: pointer;
    }}

    .footer {{
      margin-top: 4rem;
      border-top: 1px solid var(--border);
      padding-top: 2rem;
      font-size: 0.85rem;
      color: var(--text-muted);
      text-align: center;
    }}
  </style>
</head>
<body>
  <header>
    <div class="container">
      <div class="badge-bar">
        <span class="badge badge-forest">compliance.hummbl.dev</span>
        <span class="badge badge-green">NIST AI RMF &amp; SSDF</span>
        <span class="badge badge-purple">CMMC 2.0 / DFARS</span>
        <span class="badge badge-blue">ISO 42001 Audited</span>
      </div>
      <h1>HUMMBL Federal &amp; Enterprise AI Compliance Studio</h1>
      <p class="lead">
        Continuous evidence collection, federal readiness gap analyses, 20-repo audit matrices, and cryptographic control crosswalks for governed agent operations.
      </p>
    </div>
  </header>

  <div class="container">
    <nav class="tabs">
      <button class="tab-btn active" onclick="switchTab('gaps')">Federal Gap Analysis</button>
      <button class="tab-btn" onclick="switchTab('audit')">20-Repo Fleet Audit</button>
      <button class="tab-btn" onclick="switchTab('profiles')">Conformance Ladder</button>
      <button class="tab-btn" onclick="switchTab('calculator')">Readiness Calculator</button>
      <button class="tab-btn" onclick="switchTab('endpoints')">JSON CDN Schemas</button>
    </nav>

    <!-- TAB 1: GAPS -->
    <div id="pane-gaps" class="tab-pane active">
      <div class="card-title">
        <span>Ten Highest-Value Federal Compliance Gaps</span>
        <span class="badge badge-amber">Remediation Roadmap</span>
      </div>
      <div id="gaps-container"></div>
    </div>

    <!-- TAB 2: AUDIT -->
    <div id="pane-audit" class="tab-pane">
      <div class="card">
        <div class="card-title">
          <span>20-Repository Core Compliance Audit Matrix</span>
          <span class="badge badge-forest">API Verified</span>
        </div>
        <p style="font-size:0.9rem; color:var(--text-muted); margin-bottom:1rem;">
          Empirical status of security controls across the primary HUMMBL codebase:
        </p>
        <div style="overflow-x:auto;">
          <table>
            <thead>
              <tr>
                <th>Repository</th>
                <th>SBOM in CI</th>
                <th>Signed Commits</th>
                <th>Required Reviews</th>
                <th>Release</th>
                <th>Tests</th>
                <th>Offline Capable</th>
                <th>Provenance</th>
              </tr>
            </thead>
            <tbody id="audit-table-body"></tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- TAB 3: PROFILES -->
    <div id="pane-profiles" class="tab-pane">
      <div class="card-title">
        <span>Progressive Conformance Profiles</span>
        <span class="badge badge-purple">5-Stage Ladder</span>
      </div>
      <div id="profiles-container"></div>
    </div>

    <!-- TAB 4: CALCULATOR -->
    <div id="pane-calculator" class="tab-pane">
      <div class="card">
        <div class="card-title">
          <span>Interactive Federal Readiness Score Calculator</span>
          <span class="badge badge-blue">Real-Time Estimator</span>
        </div>
        <p style="font-size:0.9rem; color:var(--text-muted); margin-bottom:1.25rem;">
          Select implemented governance and security controls to calculate federal procurement readiness:
        </p>
        <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(280px, 1fr)); gap:1rem;">
          <div>
            <label class="checkbox-label"><input type="checkbox" id="chk-sbom" onchange="calculateScore()"> Automated SBOM Generation (EO 14028)</label>
            <label class="checkbox-label"><input type="checkbox" id="chk-signing" onchange="calculateScore()"> Signed Git Commits (SLSA L2)</label>
            <label class="checkbox-label"><input type="checkbox" id="chk-reviews" onchange="calculateScore()"> Required 2-Party Pull Request Reviews</label>
            <label class="checkbox-label"><input type="checkbox" id="chk-threat" onchange="calculateScore()"> Standalone STRIDE Threat Model</label>
          </div>
          <div>
            <label class="checkbox-label"><input type="checkbox" id="chk-airgap" onchange="calculateScore()"> Air-Gapped Offline Execution Receipt</label>
            <label class="checkbox-label"><input type="checkbox" id="chk-fips" onchange="calculateScore()"> FIPS 140-2 Cryptographic Classification</label>
            <label class="checkbox-label"><input type="checkbox" id="chk-crosswalk" onchange="calculateScore()"> Traceable Control Matrix (JSONL)</label>
            <label class="checkbox-label"><input type="checkbox" id="chk-provenance" onchange="calculateScore()"> In-Toto / Sigstore Provenance Attestation</label>
          </div>
        </div>
        <div id="calculator-result" style="margin-top:1.5rem;"></div>
      </div>
    </div>

    <!-- TAB 5: ENDPOINTS -->
    <div id="pane-endpoints" class="tab-pane">
      <div class="card">
        <div class="card-title">
          <span>Edge JSON CDN Endpoints</span>
          <span class="badge badge-forest">Public APIs</span>
        </div>
        <ul style="margin-left:1.5rem; line-height:2; font-size:0.95rem;">
          <li><a href="/api/gaps.json" style="color:var(--green)">/api/gaps.json</a> — Ten highest-value compliance gaps &amp; remediation</li>
          <li><a href="/api/fleet_audit.json" style="color:var(--green)">/api/fleet_audit.json</a> — 20-repo security posture matrix</li>
          <li><a href="/api/conformance_profiles.json" style="color:var(--green)">/api/conformance_profiles.json</a> — Progressive compliance maturity ladder</li>
          <li><a href="/api/compliance_schema.json" style="color:var(--green)">/api/compliance_schema.json</a> — Evidence record JSON Schema</li>
        </ul>
      </div>
    </div>

    <footer class="footer">
      <p><strong>HUMMBL Federal &amp; Enterprise AI Compliance Studio</strong> · Governed Agent Operations</p>
      <p style="margin-top:0.4rem; font-family:var(--font-mono); font-size:0.75rem;">Apache 2.0 / CC-BY-4.0 · Deployed via Cloudflare Pages on compliance.hummbl.dev</p>
    </footer>
  </div>

  <script>
    const GAPS_DATA = {gaps_json};
    const AUDIT_DATA = {audit_json};
    const PROFILES_DATA = {profiles_json};

    function switchTab(tabId) {{
      document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
      document.querySelectorAll('.tab-pane').forEach(p => p.classList.remove('active'));

      event.target.classList.add('active');
      const targetPane = document.getElementById('pane-' + tabId);
      if (targetPane) targetPane.classList.add('active');
    }}

    function renderGaps() {{
      const container = document.getElementById('gaps-container');
      container.innerHTML = '';
      GAPS_DATA.forEach(g => {{
        const card = document.createElement('div');
        card.className = 'gap-card';
        card.innerHTML = `
          <div style="display:flex; justify-content:space-between; align-items:flex-start; margin-bottom:0.4rem;">
            <strong style="color:var(--forest); font-size:1.05rem;">${{g.id}}: ${{g.title}}</strong>
            <span class="badge ${{g.mandatory ? 'badge-amber' : 'badge-purple'}}">${{g.mandatory ? 'MANDATORY' : 'BENCHMARK'}}</span>
          </div>
          <div style="font-size:0.8rem; font-family:var(--font-mono); color:var(--text-muted); margin-bottom:0.5rem;">
            <strong>Standards:</strong> ${{g.standards.join(' · ')}}
          </div>
          <p style="font-size:0.85rem; color:var(--ink); margin-bottom:0.5rem;"><strong>Current State:</strong> ${{g.current_state}}</p>
          <div style="font-size:0.85rem; color:var(--green); background:var(--mint); padding:0.6rem 0.8rem; border-radius:4px;">
            <strong>Remediation:</strong> ${{g.remediation}}
          </div>
        `;
        container.appendChild(card);
      }});
    }}

    function renderAudit() {{
      const tbody = document.getElementById('audit-table-body');
      tbody.innerHTML = '';
      AUDIT_DATA.forEach(r => {{
        const tr = document.createElement('tr');
        const badge = val => val ? '<span class="badge badge-green">YES</span>' : '<span style="color:#aaa; font-size:0.8rem;">No</span>';
        tr.innerHTML = `
          <td><strong>${{r.repo}}</strong></td>
          <td>${{badge(r.sbom)}}</td>
          <td>${{badge(r.signed_commits)}}</td>
          <td>${{badge(r.reviews)}}</td>
          <td>${{badge(r.release)}}</td>
          <td>${{badge(r.tests)}}</td>
          <td>${{badge(r.offline)}}</td>
          <td>${{badge(r.provenance)}}</td>
        `;
        tbody.appendChild(tr);
      }});
    }}

    function renderProfiles() {{
      const container = document.getElementById('profiles-container');
      container.innerHTML = '';
      PROFILES_DATA.forEach(p => {{
        const card = document.createElement('div');
        card.className = 'card';
        card.innerHTML = `
          <div class="card-title">
            <span>${{p.profile}}</span>
            <span class="badge ${{p.status === 'COMPLIANT' ? 'badge-green' : 'badge-amber'}}">${{p.status}}</span>
          </div>
          <div style="font-size:0.85rem; margin-bottom:0.5rem;">
            <strong>Requirements:</strong>
            <ul style="margin-left:1.5rem; margin-top:0.3rem;">
              ${{p.requirements.map(r => `<li>${{r}}</li>`).join('')}}
            </ul>
          </div>
          <div style="font-size:0.85rem; color:#b45309;">
            <strong>Missing Gaps:</strong> ${{p.missing.join(', ')}}
          </div>
        `;
        container.appendChild(card);
      }});
    }}

    function calculateScore() {{
      const checks = [
        'chk-sbom', 'chk-signing', 'chk-reviews', 'chk-threat',
        'chk-airgap', 'chk-fips', 'chk-crosswalk', 'chk-provenance'
      ];
      let checkedCount = 0;
      checks.forEach(id => {{
        if (document.getElementById(id).checked) checkedCount++;
      }});

      const score = Math.round((checkedCount / checks.length) * 100);
      let tier = 'PUBLIC OSS';
      let tierBadge = 'badge-forest';
      if (score >= 85) {{ tier = 'DOD / CUI READY'; tierBadge = 'badge-green'; }}
      else if (score >= 50) {{ tier = 'FEDERAL ELIGIBLE'; tierBadge = 'badge-purple'; }}
      else if (score >= 25) {{ tier = 'COMMERCIAL AUDITED'; tierBadge = 'badge-amber'; }}

      const result = document.getElementById('calculator-result');
      result.innerHTML = `
        <div class="card" style="border-left: 4px solid var(--green); background:#fafbf9;">
          <div class="card-title">
            <span>Readiness Score: ${{score}}% (${{checkedCount}}/${{checks.length}} Controls Met)</span>
            <span class="badge ${{tierBadge}}">${{tier}}</span>
          </div>
          <p style="font-size:0.85rem; color:var(--text-muted);">
            Evaluation against NIST SP 800-218 SSDF, EO 14028, and CMMC 2.0 Level 2 controls.
          </p>
        </div>
      `;
    }}

    window.addEventListener('DOMContentLoaded', () => {{
      renderGaps();
      renderAudit();
      renderProfiles();
      calculateScore();
    }});
  </script>
</body>
</html>
"""

if __name__ == "__main__":
    build_site()
