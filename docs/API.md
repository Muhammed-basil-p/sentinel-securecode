# Sentinel SecureCode Analyzer — API Reference

Base URL: `http://localhost:8000`

Authentication: Bearer JWT in `Authorization` header or `access_token` HttpOnly cookie.

---

## Authentication

### `POST /auth/register`

Register a new user. Admin role cannot be self-assigned.

**Body:**
```json
{
  "email": "analyst@company.com",
  "password": "securepass123",
  "full_name": "Jane Analyst",
  "role": "security_analyst"
}
```

**Roles:** `viewer` | `security_analyst` (default: `viewer`)

---

### `POST /auth/login`

**Body:**
```json
{
  "email": "analyst@company.com",
  "password": "securepass123"
}
```

**Response:**
```json
{
  "access_token": "eyJ...",
  "token_type": "bearer",
  "user": {
    "id": "uuid",
    "email": "analyst@company.com",
    "role": "security_analyst",
    "is_verified": true
  }
}
```

Sets HttpOnly `access_token` cookie.

---

### `POST /auth/logout`

Clears session cookie.

---

### `GET /auth/me`

Returns current authenticated user. Requires auth.

---

### `POST /auth/verify-email/{token}`

Marks email as verified (mock flow in development auto-verifies on register).

---

## Scans

### `POST /scans/upload`

Upload ZIP for analysis. Requires **Security Analyst** or **Admin**.

**Content-Type:** `multipart/form-data`

| Field | Type | Description |
|-------|------|-------------|
| `file` | file | `.zip` archive |
| `project_name` | string | Display name |

**Response:** `202` — `ScanSummary` with `id` for polling/WebSocket.

**Rate limit:** Configurable per hour (`SCAN_RATE_LIMIT_PER_HOUR`).

---

### `GET /scans`

List scans for current user (all scans for Admin).

---

### `GET /scans/{scan_id}`

Full scan with vulnerabilities array.

---

### `GET /scans/{scan_id}/score`

```json
{
  "total_score": 42.5,
  "score_after_fix": 58.0,
  "categories": {
    "authentication": { "weight": 15, "score": 60, "issue_count": 2 }
  },
  "missing_controls": ["Improve input security controls"],
  "improvement_potential": 15.5
}
```

---

### `GET /scans/{scan_id}/export/pdf`

Downloads PDF security report.

---

### `GET /scans/{scan_id}/export/csv`

Downloads CSV vulnerability list.

---

## WebSocket

### `WS /scans/ws/{scan_id}`

Real-time scan events.

**Message types:**

| type | fields | Description |
|------|--------|-------------|
| `status` | `progress`, `message` | Phase update |
| `vulnerability` | `vulnerability`, `progress` | New finding |
| `complete` | `score`, `score_after_fix`, `progress=100` | Scan done |
| `error` | `message` | Failure |

**Example:**
```json
{
  "type": "vulnerability",
  "scan_id": "uuid",
  "progress": 45,
  "message": "Detected: SQL Injection via string concatenation",
  "vulnerability": {
    "title": "SQL Injection via string concatenation",
    "severity": "critical",
    "file_path": "vulnerable_app.py"
  }
}
```

---

## Health

### `GET /health`

```json
{ "status": "healthy", "service": "sentinel-securecode" }
```

---

## Error Codes

| Code | Meaning |
|------|---------|
| 400 | Invalid ZIP / validation error |
| 401 | Not authenticated |
| 403 | Insufficient RBAC role |
| 404 | Scan not found |
| 429 | Rate limit exceeded |

---

## RBAC Matrix

| Endpoint | Viewer | Security Analyst | Admin |
|----------|--------|------------------|-------|
| View own scans | ✓ | ✓ | ✓ |
| View all scans | | | ✓ |
| Upload scan | | ✓ | ✓ |
| Export reports | ✓ | ✓ | ✓ |
