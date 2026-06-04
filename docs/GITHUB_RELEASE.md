# GitHub Release Checklist

Use this before making the repository public.

---

## Task 8 — Screenshot Capture Guide

Capture these pages **after** logging in as Security Analyst and completing one scan with `sample-project`:

| Priority | Route | Filename | What to show |
|----------|-------|----------|--------------|
| 1 | `/` | `docs/screenshots/dashboard.png` | Full dashboard: KPI cards, score gauge, upload zone, charts |
| 2 | `/scans/{id}` | `docs/screenshots/scan-results.png` | Project name, dual score gauges, PDF/CSV buttons |
| 3 | `/scans/{id}` (scroll) | `docs/screenshots/sqli-remediation.png` | Auto-Fixable SQL Injection before/after code blocks |
| 4 | `/vulnerabilities` | `docs/screenshots/vulnerabilities.png` | Full vulnerability table with severity badges |
| 5 | `/analytics` | `docs/screenshots/analytics.png` | Category bar chart and trend visuals |
| 6 (optional) | `/login` | `docs/screenshots/login.png` | Branded login — only if README needs auth context |

**Tips:** 1440px+ width, dark theme, no personal email in crop (blur if needed), real scan data not empty state.

---

## Pre-Upload — Must Fix

- [ ] Remove `backend/.env` from git if ever staged (`git rm --cached backend/.env`)
- [ ] Confirm `.gitignore` excludes `node_modules/`, `.venv/`, `__pycache__/`, `.env`
- [ ] Copy `backend/.env.example` → `backend/.env` locally only (never commit)
- [ ] Copy `frontend/.env.example` → `frontend/.env` for Docker/local
- [ ] Add screenshots to `docs/screenshots/` and verify README image links load
- [ ] Replace placeholder email in `SECURITY.md` with your contact
- [ ] Set GitHub repo description + topics: `security`, `fastapi`, `react`, `static-analysis`, `devsecops`

---

## Pre-Upload — Recommended

- [ ] Add GitHub Actions: backend lint, frontend `npm run build`
- [ ] Add `CHANGELOG.md` for v1.0.0-mvp
- [ ] Remove or document duplicate `/history` route
- [ ] Wire dashboard severity chart to real API data
- [ ] Add WebSocket auth check for scan ownership
- [ ] Pin `package-lock.json` (already present) in repo
- [ ] Enable GitHub Private Vulnerability Reporting

---

## Publishing Steps

1. `git init` (if needed) → `git add .` → review `git status` (no secrets)
2. `git commit -m "chore: prepare Sentinel SecureCode for public release"`
3. Create GitHub repo (public, no README if pushing existing)
4. `git remote add origin git@github.com:YOUR_USER/sentinel-securecode.git`
5. `git push -u origin main`
6. Create **Release v1.0.0-mvp** with notes from `CHANGELOG.md`
7. Add screenshots to README via `docs/screenshots/`

---

## Post-Release

- [ ] Star/watch own repo for issue tracking
- [ ] Link repo from LinkedIn / portfolio
- [ ] Monitor Dependabot alerts
- [ ] Plan v1.1: tests, CI, refresh tokens, Redis rate limits

---

## Missing Items Summary

| Item | Priority |
|------|----------|
| Screenshots | **Required** for polished README |
| CI pipeline | High |
| Automated tests | High |
| WebSocket authorization | Medium |
| Remove hardcoded demo chart data | Low |
| Alembic migrations or drop dependency | Low |
