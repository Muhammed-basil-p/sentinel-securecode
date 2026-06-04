# Security Policy

## Supported Versions

| Version | Supported          |
| ------- | ------------------ |
| 1.0.x   | :white_check_mark: |

## Reporting a Vulnerability

**Please do not open public GitHub issues for security vulnerabilities.**

If you discover a security issue in Sentinel SecureCode Analyzer:

1. Email the maintainer (replace with your contact) or use [GitHub Private Vulnerability Reporting](https://docs.github.com/en/code-security/security-advisories/working-with-repository-advisories/configuring-private-vulnerability-reporting-for-a-repository) if enabled.
2. Include:
   - Description of the vulnerability
   - Steps to reproduce
   - Impact assessment
   - Suggested fix (if any)

We aim to acknowledge reports within **72 hours** and provide an initial assessment within **7 days**.

## Scope

In scope:

- Authentication, authorization (RBAC), and session handling
- ZIP upload and extraction (path traversal, zip bombs)
- SQL injection detection/remediation logic
- API input validation and rate limiting
- Secret handling in configuration

Out of scope for this MVP:

- Vulnerabilities in third-party dependencies (report via their maintainers; we will track CVEs separately)
- Social engineering or physical attacks
- Denial-of-service at scale (basic rate limits exist but are in-memory)

## Secure Deployment Checklist

Before production:

- [ ] Set a strong `SECRET_KEY` (`openssl rand -hex 32`)
- [ ] Use managed PostgreSQL with TLS
- [ ] Set `ENVIRONMENT=production`, `COOKIE_SECURE=true`
- [ ] Restrict `CORS_ORIGINS` to your frontend domain only
- [ ] Run behind HTTPS (reverse proxy)
- [ ] Do not commit `.env` files
- [ ] Change default admin credentials from `seed_admin.py`
- [ ] Review upload size limits (`UPLOAD_MAX_MB`)

## Known Limitations (MVP)

- JWT is stored in `localStorage` on the frontend (XSS risk); HttpOnly cookies are also set but the SPA primarily uses Bearer tokens.
- Scan rate limiting is per-process memory, not distributed.
- Static analysis only — no runtime/DAST scanning.
- Email verification is auto-enabled in `development` mode.

Thank you for helping keep this project secure.
