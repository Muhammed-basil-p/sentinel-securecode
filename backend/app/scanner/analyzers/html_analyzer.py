import re
from pathlib import Path

from app.scanner.findings import Finding

HEADER_CHECKS = [
    ("Content-Security-Policy", "security_headers", "Missing Content-Security-Policy"),
    ("Strict-Transport-Security", "security_headers", "Missing HSTS header"),
    ("X-Frame-Options", "security_headers", "Missing X-Frame-Options"),
    ("X-Content-Type-Options", "security_headers", "Missing X-Content-Type-Options"),
]


class HtmlAnalyzer:
    EXTENSIONS = {".html", ".htm"}

    def analyze(self, file_path: Path, content: str) -> list[Finding]:
        findings: list[Finding] = []
        rel = str(file_path)
        lines = content.splitlines()

        for i, line in enumerate(lines, 1):
            if re.search(r"on\w+\s*=", line, re.I):
                findings.append(
                    Finding(
                        category="input_security",
                        title="Inline event handler (XSS risk)",
                        description="Inline handlers can execute injected scripts.",
                        severity="medium",
                        file_path=rel,
                        line_number=i,
                        code_snippet=line.strip()[:200],
                        recommendation="Use addEventListener with sanitized data.",
                        cwe_id="CWE-79",
                    )
                )

        # Meta/header hints in HTML templates
        for header, category, title in HEADER_CHECKS:
            if header.lower() not in content.lower():
                findings.append(
                    Finding(
                        category=category,
                        title=title,
                        description=f"Response/template does not reference {header}.",
                        severity="low",
                        file_path=rel,
                        line_number=1,
                        recommendation=f"Configure {header} on the web server or framework.",
                        cwe_id="CWE-693",
                    )
                )
                break  # one header finding per file to reduce noise

        return findings
