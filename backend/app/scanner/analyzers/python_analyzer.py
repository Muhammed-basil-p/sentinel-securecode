import ast
import re
from pathlib import Path

from app.scanner.findings import Finding

SQL_KEYWORDS = re.compile(r"\b(SELECT|INSERT|UPDATE|DELETE|DROP|UNION)\b", re.I)
SECRET_PATTERNS = [
    (re.compile(r'(?i)(api[_-]?key|secret|password|token)\s*=\s*["\'][^"\']{8,}["\']'), "Hardcoded secret"),
    (re.compile(r'(?i)password\s*=\s*["\'][^"\']+["\']'), "Hardcoded password"),
]
WEAK_HASH = re.compile(r"(md5|sha1)\s*\(", re.I)
PLAIN_PASSWORD_STORE = re.compile(r"password\s*=\s*request\.(form|args|json)", re.I)


class PythonAnalyzer:
    def analyze(self, file_path: Path, content: str) -> list[Finding]:
        findings: list[Finding] = []
        rel = str(file_path)
        lines = content.splitlines()

        for i, line in enumerate(lines, 1):
            for pattern, title in SECRET_PATTERNS:
                if pattern.search(line) and "os.environ" not in line and "getenv" not in line:
                    findings.append(
                        Finding(
                            category="secrets_management",
                            title=title,
                            description="Sensitive credential stored in source code.",
                            severity="critical",
                            file_path=rel,
                            line_number=i,
                            code_snippet=line.strip()[:200],
                            recommendation="Use environment variables or a secrets manager.",
                            cwe_id="CWE-798",
                        )
                    )

            if WEAK_HASH.search(line):
                findings.append(
                    Finding(
                        category="authentication",
                        title="Weak password hashing",
                        description="MD5/SHA1 are unsuitable for password storage.",
                        severity="high",
                        file_path=rel,
                        line_number=i,
                        code_snippet=line.strip()[:200],
                        recommendation="Use bcrypt, Argon2, or scrypt.",
                        cwe_id="CWE-328",
                    )
                )

            if "eval(" in line or "exec(" in line:
                findings.append(
                    Finding(
                        category="input_security",
                        title="Dangerous code execution",
                        description="eval/exec on untrusted input enables RCE.",
                        severity="critical",
                        file_path=rel,
                        line_number=i,
                        code_snippet=line.strip()[:200],
                        recommendation="Avoid eval/exec; use safe parsers.",
                        cwe_id="CWE-94",
                    )
                )

        try:
            tree = ast.parse(content, filename=rel)
        except SyntaxError:
            return findings

        findings.extend(self._analyze_ast(tree, rel, content))
        return findings

    def _analyze_ast(self, tree: ast.AST, rel: str, content: str) -> list[Finding]:
        findings: list[Finding] = []
        lines = content.splitlines()

        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                func_name = self._call_name(node)
                if func_name in ("execute", "executemany", "raw", "raw_query"):
                    sqli = self._check_sql_injection(node, rel, lines)
                    if sqli:
                        findings.append(sqli)

            if isinstance(node, ast.FunctionDef):
                if node.name in ("login", "signin") and not self._has_password_hashing(node):
                    findings.append(
                        Finding(
                            category="authentication",
                            title="Missing password hashing in login",
                            description=f"Function '{node.name}' may store/compare passwords insecurely.",
                            severity="high",
                            file_path=rel,
                            line_number=node.lineno,
                            recommendation="Hash passwords with bcrypt before storage/comparison.",
                            cwe_id="CWE-256",
                        )
                    )

        # RBAC / auth middleware checks at module level
        if "FastAPI" in content or "flask" in content.lower():
            if not re.search(r"(Depends|@login_required|authenticate|jwt|OAuth2)", content, re.I):
                if re.search(r"@app\.(get|post|put|delete)|@router\.(get|post)", content):
                    findings.append(
                        Finding(
                            category="api_security",
                            title="Missing authentication middleware",
                            description="API routes detected without visible auth dependency.",
                            severity="medium",
                            file_path=rel,
                            line_number=1,
                            recommendation="Protect routes with JWT/session middleware.",
                            cwe_id="CWE-306",
                        )
                    )

        return findings

    def _call_name(self, node: ast.Call) -> str | None:
        if isinstance(node.func, ast.Attribute):
            return node.func.attr
        if isinstance(node.func, ast.Name):
            return node.func.id
        return None

    def _check_sql_injection(self, node: ast.Call, rel: str, lines: list[str]) -> Finding | None:
        if not node.args:
            return None
        first = node.args[0]
        line_no = getattr(first, "lineno", node.lineno)
        snippet = lines[line_no - 1].strip()[:200] if 0 < line_no <= len(lines) else ""

        vulnerable = False
        if isinstance(first, ast.JoinedStr):  # f-string
            vulnerable = True
        elif isinstance(first, ast.BinOp) and isinstance(first.op, ast.Add):
            vulnerable = True
        elif isinstance(first, ast.Constant) and isinstance(first.value, str):
            if "%" not in first.value and "?" not in first.value:
                if re.search(r"\{.*\}", first.value) or "+" in snippet:
                    vulnerable = True

        if isinstance(first, ast.Call) and isinstance(first.func, ast.Attribute):
            if first.func.attr == "format":
                vulnerable = True

        if not vulnerable:
            return None

        from app.remediation.sqli_fix import generate_parameterized_fix

        fixed = generate_parameterized_fix(snippet or ast.unparse(first) if hasattr(ast, "unparse") else "")
        return Finding(
            category="input_security",
            title="SQL Injection via string concatenation",
            description="SQL query built with dynamic string concatenation or f-strings.",
            severity="critical",
            file_path=rel,
            line_number=line_no,
            code_snippet=snippet,
            recommendation="Use parameterized queries with placeholders.",
            auto_fixable=bool(fixed),
            fixed_code=fixed,
            cwe_id="CWE-89",
        )

    def _has_password_hashing(self, func: ast.FunctionDef) -> bool:
        for node in ast.walk(func):
            if isinstance(node, ast.Call):
                name = self._call_name(node)
                if name in ("hash", "check_password_hash", "verify", "bcrypt", "argon2"):
                    return True
                if isinstance(node.func, ast.Attribute) and node.func.attr in (
                    "hashpw",
                    "checkpw",
                    "generate_password_hash",
                    "check_password_hash",
                ):
                    return True
        return False
