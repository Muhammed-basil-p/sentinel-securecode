# Contributing to Sentinel SecureCode Analyzer

Thank you for your interest in contributing. This project is an open-source security analysis platform built with FastAPI and React.

## Getting Started

1. Fork the repository and clone your fork.
2. Read [README.md](README.md) for local setup (backend, frontend, PostgreSQL).
3. Copy environment templates:
   ```bash
   cp backend/.env.example backend/.env
   cp frontend/.env.example frontend/.env
   ```
4. Create a feature branch:
   ```bash
   git checkout -b feature/your-feature-name
   ```

## Development Standards

### Backend (Python)

- Python **3.12+**
- Follow existing module layout under `backend/app/`
- Use type hints and async SQLAlchemy patterns
- Run the API: `uvicorn app.main:app --reload --port 8000`
- New analyzers belong in `backend/app/scanner/analyzers/`

### Frontend (TypeScript)

- React 18 + TypeScript strict mode
- Tailwind utility classes; match existing `glass-card` / `btn-primary` patterns
- Path alias `@/` maps to `frontend/src/`
- Run: `npm run dev` from `frontend/`

### Commits

Use clear, imperative messages:

- `feat: add XSS analyzer for inline scripts`
- `fix: multipart upload boundary in scan API client`
- `docs: update API reference for export endpoints`

## Pull Request Process

1. Ensure the app runs locally (upload `sample-project` as a ZIP and complete a scan).
2. Update `docs/API.md` if you change endpoints or request/response shapes.
3. Do not commit secrets, `node_modules/`, `.venv/`, or `.env` files.
4. Open a PR with:
   - Summary of changes
   - How you tested
   - Screenshots for UI changes

## Code of Conduct

Be respectful and constructive. Security tooling affects real systems — prioritize accuracy and responsible disclosure over sensational findings.

## Questions

Open a GitHub Discussion or issue labeled `question` for setup help or design proposals.
