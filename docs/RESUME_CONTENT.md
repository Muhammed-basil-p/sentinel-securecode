# Resume & Portfolio Copy — Sentinel SecureCode Analyzer

Use these as-is or adapt with your name and metrics.

---

## Short Resume Description (1–2 lines)

**Sentinel SecureCode Analyzer** — Full-stack security SaaS that scans uploaded source ZIPs, detects vulnerabilities via AST/static analysis, computes weighted security scores, and auto-suggests SQL injection fixes. Built with FastAPI, PostgreSQL, React, and TypeScript.

---

## Medium Resume Description (bullet-friendly)

**Sentinel SecureCode Analyzer** | FastAPI · React · PostgreSQL · Docker

- Developed a security analysis platform that ingests ZIP archives and runs multi-language static analysis (Python, JavaScript/TypeScript, HTML).
- Implemented a weighted **0–100 security scoring engine** across 10 categories (authentication, secrets, API security, etc.).
- Built **SQL injection detection and auto-remediation** with before/after score comparison and patched-code preview.
- Designed **JWT authentication, RBAC** (Admin / Security Analyst / Viewer), and secure ZIP extraction with path-traversal protection.
- Delivered **real-time scan progress** over WebSockets, **PDF/CSV exports**, and a React dashboard with Recharts analytics.
- Containerized services with **Docker Compose** (PostgreSQL, API, frontend).

---

## Portfolio Description (project page)

### Sentinel SecureCode Analyzer

A production-style open-source platform for **automated source-code security review**. Security teams and developers upload a project ZIP; Sentinel extracts files safely, runs static analyzers, and returns actionable findings with severity, CWE references, and remediation guidance.

**Highlights**

- **Security Score Engine** — Category-weighted scoring with missing-control recommendations.
- **Live Operations Dashboard** — Upload zone, score gauges, severity charts, and scan history.
- **SQL Injection Remediation** — Detects unsafe query construction and shows parameterized fix examples.
- **Enterprise-oriented features** — Role-based access, rate limiting, PDF reports, CSV exports, OpenAPI docs.

**Stack:** React, TypeScript, Tailwind CSS, FastAPI, SQLAlchemy, PostgreSQL, ReportLab, Docker.

**Demo:** Run locally with Docker Compose or dev servers; scan the included `sample-project` vulnerable app.

---

## LinkedIn Description

I built **Sentinel SecureCode Analyzer**, an open-source security platform that analyzes uploaded web application source code and delivers a weighted security score, vulnerability reports, and SQL injection remediation suggestions.

The system uses **FastAPI + PostgreSQL** on the backend with JWT auth, RBAC, secure ZIP handling, and WebSocket-based live scan updates. The **React + TypeScript** frontend provides a security operations dashboard, analytics charts, and PDF/CSV export.

Technologies: Python, FastAPI, SQLAlchemy, PostgreSQL, React, TypeScript, Tailwind CSS, Docker, WebSockets, static/AST analysis.

#Cybersecurity #ApplicationSecurity #FastAPI #React #OpenSource #DevSecOps
