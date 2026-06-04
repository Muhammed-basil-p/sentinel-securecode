import re
from pathlib import Path

from app.scanner.findings import Finding

PATTERNS: list[tuple[re.Pattern, str, str, str, str]] = [
    (
        re.compile(r'innerHTML\s*=\s*[^;]+'),
        "XSS via innerHTML",
        "Assigning unsanitized content to innerHTML enables XSS.",
        "input_security",
        "CWE-79",
    ),
    (
        re.compile(r'dangerouslySetInnerHTML'),
        "React dangerouslySetInnerHTML",
        "Rendering raw HTML without sanitization.",
        "input_security",
        "CWE-79",
    ),
    (
        re.compile(r'eval\s*\('),
        "JavaScript eval() usage",
        "eval executes arbitrary code.",
        "input_security",
        "CWE-94",
    ),
    (
        re.compile(r'(api[_-]?key|secret|password|token)\s*[:=]\s*["\'][^"\']{8,}["\']', re.I),
        "Hardcoded secret in JavaScript",
        "Credentials exposed in client or server JS.",
        "secrets_management",
        "CWE-798",
    ),
    (
        re.compile(r'\.query\s*\(\s*[`"\'].*\$\{', re.I),
        "SQL/template injection in query",
        "Dynamic SQL built with template literals.",
        "input_security",
        "CWE-89",
    ),
    (
        re.compile(r'express\s*\(\s*\)\s*;?\s*$'),
        "Express without security middleware",
        "Check helmet, rate limiting, and auth.",
        "api_security",
        "CWE-693",
    ),
]


class JavaScriptAnalyzer:
    EXTENSIONS = {".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs"}

    def analyze(self, file_path: Path, content: str) -> list[Finding]:
        findings: list[Finding] = []
        rel = str(file_path)
        lines = content.splitlines()

        for i, line in enumerate(lines, 1):
            for pattern, title, desc, category, cwe in PATTERNS:
                if pattern.search(line):
                    findings.append(
                        Finding(
                            category=category,
                            title=title,
                            description=desc,
                            severity="high" if category == "input_security" else "medium",
                            file_path=rel,
                            line_number=i,
                            code_snippet=line.strip()[:200],
                            recommendation="Sanitize input, use parameterized queries, avoid eval.",
                            cwe_id=cwe,
                        )
                    )

        if "rateLimit" not in content and "rate-limit" not in content:
            if re.search(r"express\s*\(|Router\s*\(", content):
                findings.append(
                    Finding(
                        category="rate_limiting",
                        title="Missing rate limiting",
                        description="Express app without visible rate limit middleware.",
                        severity="medium",
                        file_path=rel,
                        line_number=1,
                        recommendation="Add express-rate-limit or similar.",
                        cwe_id="CWE-770",
                    )
                )

        if not re.search(r"(authenticate|authorize|jwt|passport|authMiddleware)", content, re.I):
            if re.search(r"router\.(get|post|put|delete)|app\.(get|post)", content, re.I):
                findings.append(
                    Finding(
                        category="authorization",
                        title="Unprotected API routes",
                        description="Routes may lack authentication checks.",
                        severity="medium",
                        file_path=rel,
                        line_number=1,
                        recommendation="Add auth middleware to sensitive routes.",
                        cwe_id="CWE-862",
                    )
                )

        return findings
