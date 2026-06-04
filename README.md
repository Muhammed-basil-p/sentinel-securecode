# Sentinel SecureCode Analyzer

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.12+-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=black)](https://react.dev/)

**Sentinel SecureCode Analyzer** is an open-source security operations platform that ingests web application source code as a ZIP archive, runs multi-language static analysis, calculates a weighted security score, detects vulnerabilities with CWE mapping, and suggests **SQL injection auto-remediation** with before/after score comparison.

Built as a portfolio-grade MVP demonstrating full-stack architecture, DevSecOps patterns, and production-oriented security controls.

---

## Features

| Feature | Description |
|---------|-------------|
| **Security Score Engine** | Weighted 0–100 score across 10 categories (auth, secrets, API security, etc.) |
| **Source Code Scanning** | Secure ZIP upload; Python, JavaScript/TypeScript, HTML/CSS analysis |
| **Vulnerability Detection** | AST + regex findings with severity, CWE IDs, file/line references |
| **SQL Injection Auto-Remediation** | Detects unsafe queries; shows parameterized fix snippets |
| **Security Analytics Dashboard** | Recharts visualizations for scores, severity, and trends |
| **PDF Reports** | Downloadable executive-style scan report |
| **CSV Exports** | Export all vulnerabilities for spreadsheets or SIEM |
| **Historical Tracking** | Per-user scan history with status and scores |
| **Authentication** | JWT access tokens + HttpOnly cookie support |
| **RBAC** | Roles: Admin, Security Analyst, Viewer |
| **Live Scan Progress** | WebSocket updates during extract → analyze → score pipeline |
| **Secure ZIP Handling** | Path traversal prevention, size limits, `PK` signature validation |
| **Rate Limiting** | Per-user hourly scan quota |
| **Dependency Analysis** | Scans `package.json` / `requirements.txt` style manifests |
| **Email Verification Flow** | Token-based verification (auto-verified in development) |
| **OpenAPI Documentation** | Interactive docs at `/docs` |

---

## Technology Stack

### Frontend

- **React** 18 — UI components and routing
- **TypeScript** — Type-safe client code
- **Tailwind CSS** — Utility-first styling (dark security theme)
- **Vite** — Dev server and build tooling
- **Recharts** — Analytics charts
- **Axios** — REST API client
- **Lucide React** — Icons

### Backend

- **FastAPI** — Async REST API
- **Python** 3.12+ — Application runtime
- **SQLAlchemy 2** (async) — ORM
- **asyncpg** — PostgreSQL driver
- **Pydantic** — Settings and validation
- **python-jose** + **passlib/bcrypt** — JWT and password hashing
- **ReportLab** — PDF generation
- **WebSockets** — Real-time scan events

### Database

- **PostgreSQL** 16+ — Users, scans, vulnerabilities (JSONB for category scores)

### Infrastructure

- **Docker Compose** — Postgres + API + frontend
- **Uvicorn** — ASGI server

---

## Architecture

```
┌─────────────┐     REST / WS      ┌──────────────┐     asyncpg    ┌────────────┐
│  React SPA  │ ◄────────────────► │   FastAPI    │ ◄────────────► │ PostgreSQL │
│  (Vite)     │   JWT + cookies    │   Scanner    │                │            │
└─────────────┘                    └──────┬───────┘                └────────────┘
                                          │
                    ┌─────────────────────┼─────────────────────┐
                    ▼                     ▼                     ▼
              ZIP Extractor        Static Analyzers      Scoring Engine
              (path safe)     (Py / JS / HTML / deps)   (weighted 0-100)
```

---

## Screenshots

> Add captures to `docs/screenshots/` — see [docs/screenshots/README.md](docs/screenshots/README.md).

### Dashboard

![Dashboard](docs/screenshots/dashboard.png)

*Security Operations Center: KPIs, score gauge, ZIP upload, and charts.*

### Security Analytics

![Security Analytics](docs/screenshots/analytics.png)

*Category scores and improvement trends across scans.*

### Scan Results

![Scan Results](docs/screenshots/scan-results.png)

*Per-project scores, missing controls, and export actions.*

### Vulnerability Table

![Vulnerabilities](docs/screenshots/vulnerabilities.png)

*Filterable vulnerability list with severity and CWE.*

### SQL Injection Remediation

![SQL Injection Remediation](docs/screenshots/sqli-remediation.png)

*Before/after code comparison for auto-fixable SQLi findings.*

---

## Prerequisites

- **Docker & Docker Compose** (recommended), or
- **Python 3.12+**, **Node.js 20+**, **PostgreSQL 16+**
- **Git**

---

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/Muhammed-basil-p/sentinel-securecode.git
cd sentinel-securecode
```

### 2. Environment variables

**Backend** — copy and edit secrets:

```bash
cp backend/.env.example backend/.env
```

Generate a production secret:

```bash
openssl rand -hex 32
# Paste into SECRET_KEY in backend/.env
```

**Frontend** — copy API URL:

```bash
cp frontend/.env.example frontend/.env
```

| Variable | Location | Description |
|----------|----------|-------------|
| `DATABASE_URL` | `backend/.env` | Async PostgreSQL URL |
| `SECRET_KEY` | `backend/.env` | JWT signing key (required) |
| `CORS_ORIGINS` | `backend/.env` | Allowed frontend origins |
| `UPLOAD_MAX_MB` | `backend/.env` | Max ZIP size (default 50) |
| `ENVIRONMENT` | `backend/.env` | `development` or `production` |
| `VITE_API_URL` | `frontend/.env` | Backend URL for browser |

### 3. Database setup

**Option A — Docker (recommended)**

PostgreSQL starts automatically via Compose (user `sentinel`, DB `sentinel_db`).

**Option B — Local PostgreSQL**

```sql
CREATE USER sentinel WITH PASSWORD 'sentinel';
CREATE DATABASE sentinel_db OWNER sentinel;
```

Tables are created automatically on API startup (`SQLAlchemy create_all`).

Optional reference schema: [`database/schema.sql`](database/schema.sql).

**Seed admin user (optional):**

```bash
cd backend
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m scripts.seed_admin
# Default: admin@sentinel.local / AdminPass123!  — change immediately
```

### 4. Backend setup

```bash
cd backend
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env               # if not done already
```

### 5. Frontend setup

```bash
cd frontend
npm install
cp .env.example .env               # if not done already
```

---

## Run Locally

### Docker Compose (full stack)

```bash
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env
docker compose up --build
```

| Service | URL |
|---------|-----|
| Frontend | http://localhost:5173 |
| API | http://localhost:8000 |
| API docs | http://localhost:8000/docs |

### Backend only

From `backend/` with venv activated and PostgreSQL running:

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

> **Note:** The application entrypoint is `app.main:app`, not `main:app`.

### Frontend only

From `frontend/`:

```bash
npm install
npm run dev
```

Ensure `VITE_API_URL` in `frontend/.env` points to the API (default `http://localhost:8000`).

---

## Quick Demo

1. Open http://localhost:5173 and **Create security analyst account** (or sign in).
2. Package the sample vulnerable app:

   ```bash
   cd sample-project
   # Linux/macOS
   zip -r ../vulnerable-demo.zip .
   # Windows PowerShell
   Compress-Archive -Path * -DestinationPath ..\vulnerable-demo.zip
   ```

3. On the dashboard, enter a **project name**, upload `vulnerable-demo.zip`.
4. Watch live progress, then review **Scan Results**, **Vulnerabilities**, and **Analytics**.
5. Export **PDF** or **CSV** from the scan results page.

---

## API Documentation

- Interactive OpenAPI: http://localhost:8000/docs
- Reference: [docs/API.md](docs/API.md)

---

## Scoring Weights

| Category | Weight |
|----------|--------|
| Authentication | 15 |
| Authorization | 15 |
| Input Security | 15 |
| API Security | 10 |
| Secrets Management | 10 |
| Session Security | 10 |
| Dependency Security | 10 |
| Logging | 10 |
| Rate Limiting | 5 |
| Security Headers | 5 |

---

## Project Layout

```
sentinel-securecode/
├── backend/app/          # FastAPI modules
├── frontend/src/         # React pages & components
├── database/             # SQL reference schema
├── docs/                 # API, audit, release checklist, resume copy
├── sample-project/       # Demo vulnerable Python app
└── docker-compose.yml
```

---

## Documentation Index

| Document | Purpose |
|----------|---------|
| [docs/PROJECT_AUDIT.md](docs/PROJECT_AUDIT.md) | Full pre-release audit report |
| [docs/GITHUB_RELEASE.md](docs/GITHUB_RELEASE.md) | Publishing checklist & screenshot guide |
| [docs/RESUME_CONTENT.md](docs/RESUME_CONTENT.md) | Resume / LinkedIn / portfolio text |
| [SECURITY.md](SECURITY.md) | Vulnerability reporting policy |
| [CONTRIBUTING.md](CONTRIBUTING.md) | Contribution guidelines |

---

## Production Readiness

This release is an **MVP (≈52/100 production readiness)** suitable for demos, portfolios, and OSS collaboration. See [docs/PROJECT_AUDIT.md](docs/PROJECT_AUDIT.md) for security gaps and recommended hardening before real production deployment.

---

## License

[MIT](LICENSE) — Copyright (c) 2026 Sentinel SecureCode Analyzer contributors.

---

## Author

Replace with your name and links when publishing:

- GitHub: [@Muhammed-basil-p](https://github.com/Muhammed-basil-p)
- Repository: [sentinel-securecode](https://github.com/Muhammed-basil-p/sentinel-securecode)
- LinkedIn: *your profile*
