-- Sentinel SecureCode Analyzer — PostgreSQL Schema
-- Generated from SQLAlchemy models (app/models/db_models.py)

CREATE TYPE user_role AS ENUM ('admin', 'security_analyst', 'viewer');
CREATE TYPE scan_status AS ENUM ('pending', 'extracting', 'analyzing', 'scoring', 'completed', 'failed');

CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) NOT NULL UNIQUE,
    hashed_password VARCHAR(255) NOT NULL,
    full_name VARCHAR(255),
    role user_role NOT NULL DEFAULT 'viewer',
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    is_verified BOOLEAN NOT NULL DEFAULT FALSE,
    verification_token VARCHAR(64),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_users_email ON users(email);

CREATE TABLE scans (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    owner_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    project_name VARCHAR(255) NOT NULL,
    status scan_status NOT NULL DEFAULT 'pending',
    security_score DOUBLE PRECISION,
    score_after_fix DOUBLE PRECISION,
    category_scores JSONB,
    missing_controls JSONB,
    file_count INTEGER NOT NULL DEFAULT 0,
    error_message TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    completed_at TIMESTAMPTZ
);

CREATE INDEX idx_scans_owner ON scans(owner_id);
CREATE INDEX idx_scans_created ON scans(created_at DESC);

CREATE TABLE vulnerabilities (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    scan_id UUID NOT NULL REFERENCES scans(id) ON DELETE CASCADE,
    category VARCHAR(64) NOT NULL,
    title VARCHAR(255) NOT NULL,
    description TEXT NOT NULL,
    severity VARCHAR(16) NOT NULL,
    file_path VARCHAR(512) NOT NULL,
    line_number INTEGER NOT NULL DEFAULT 1,
    code_snippet TEXT,
    recommendation TEXT,
    auto_fixable BOOLEAN NOT NULL DEFAULT FALSE,
    fixed_code TEXT,
    cwe_id VARCHAR(16)
);

CREATE INDEX idx_vulnerabilities_scan ON vulnerabilities(scan_id);
CREATE INDEX idx_vulnerabilities_severity ON vulnerabilities(severity);
