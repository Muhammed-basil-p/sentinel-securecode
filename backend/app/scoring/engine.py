from app.scanner.findings import Finding

CATEGORY_WEIGHTS: dict[str, int] = {
    "authentication": 15,
    "authorization": 15,
    "input_security": 15,
    "api_security": 10,
    "secrets_management": 10,
    "session_security": 10,
    "dependency_security": 10,
    "logging": 10,
    "rate_limiting": 5,
    "security_headers": 5,
}

SEVERITY_PENALTY = {
    "critical": 25,
    "high": 15,
    "medium": 8,
    "low": 3,
    "info": 1,
}

POSITIVE_CONTROLS = {
    "authentication": ["bcrypt", "argon2", "passlib", "hash_password", "OAuth2PasswordBearer"],
    "authorization": ["require_role", "RBAC", "role_required", "admin_required", "Depends(get_current"],
    "session_security": ["httponly", "secure=True", "samesite", "session.cookie"],
    "logging": ["logging.", "logger.", "structlog", "audit"],
    "rate_limiting": ["rate_limit", "RateLimiter", "slowapi", "express-rate-limit"],
    "security_headers": ["helmet", "Content-Security-Policy", "X-Frame-Options", "Strict-Transport"],
}


class SecurityScoringEngine:
    def calculate(
        self,
        findings: list[Finding],
        source_text: str = "",
        fixed_sqli_count: int = 0,
    ) -> dict:
        category_findings: dict[str, list[Finding]] = {k: [] for k in CATEGORY_WEIGHTS}
        for f in findings:
            cat = f.category if f.category in CATEGORY_WEIGHTS else "input_security"
            category_findings.setdefault(cat, []).append(f)

        categories: dict[str, dict] = {}
        missing_controls: list[str] = []

        for cat, weight in CATEGORY_WEIGHTS.items():
            cat_issues = category_findings.get(cat, [])
            penalty = sum(SEVERITY_PENALTY.get(i.severity, 5) for i in cat_issues)
            penalty = min(penalty, weight * 5)  # cap per category

            bonus = 0
            for control in POSITIVE_CONTROLS.get(cat, []):
                if control.lower() in source_text.lower():
                    bonus += 2
            bonus = min(bonus, weight // 2)

            raw_score = max(0, (weight * 5) - penalty + bonus)
            score = min(100, int((raw_score / (weight * 5)) * 100)) if weight else 100

            categories[cat] = {
                "weight": weight,
                "score": score,
                "issue_count": len(cat_issues),
                "issues": [i.title for i in cat_issues[:5]],
            }

            if score < 70:
                missing_controls.append(f"Improve {cat.replace('_', ' ')} controls")

        total = sum(categories[c]["score"] * CATEGORY_WEIGHTS[c] for c in CATEGORY_WEIGHTS)
        total_score = round(total / sum(CATEGORY_WEIGHTS.values()), 1)

        # Projected score after SQLi fixes
        sqli_critical = [f for f in findings if f.cwe_id == "CWE-89" and f.auto_fixable]
        fix_boost = min(15, fixed_sqli_count * 5 + len(sqli_critical) * 3)
        score_after_fix = min(100.0, round(total_score + fix_boost, 1))

        improvement = round(score_after_fix - total_score, 1)

        return {
            "total_score": total_score,
            "score_after_fix": score_after_fix,
            "categories": categories,
            "missing_controls": missing_controls,
            "improvement_potential": improvement,
        }
