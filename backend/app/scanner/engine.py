from pathlib import Path

from app.scanner.analyzers.dependencies import DependencyAnalyzer
from app.scanner.analyzers.html_analyzer import HtmlAnalyzer
from app.scanner.analyzers.javascript_analyzer import JavaScriptAnalyzer
from app.scanner.analyzers.python_analyzer import PythonAnalyzer
from app.scanner.findings import Finding, ScanResult

SUPPORTED = {
    ".py": "python",
    ".js": "javascript",
    ".jsx": "javascript",
    ".ts": "javascript",
    ".tsx": "javascript",
    ".mjs": "javascript",
    ".cjs": "javascript",
    ".html": "html",
    ".htm": "html",
    ".css": "css",
}

SKIP_DIRS = {"node_modules", ".git", "__pycache__", "venv", ".venv", "dist", "build", ".next"}
MAX_FILE_SIZE = 2 * 1024 * 1024


class SecurityScanEngine:
    def __init__(self) -> None:
        self.python = PythonAnalyzer()
        self.javascript = JavaScriptAnalyzer()
        self.html = HtmlAnalyzer()
        self.deps = DependencyAnalyzer()

    def scan_directory(self, root: Path) -> ScanResult:
        result = ScanResult()
        result.findings.extend(self.deps.analyze_directory(root))

        for file_path in root.rglob("*"):
            if not file_path.is_file():
                continue
            if any(part in SKIP_DIRS for part in file_path.parts):
                continue
            if file_path.stat().st_size > MAX_FILE_SIZE:
                continue

            ext = file_path.suffix.lower()
            if ext not in SUPPORTED:
                continue

            result.supported_extensions.add(ext)
            try:
                content = file_path.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue

            result.files_scanned += 1
            rel_path = file_path.relative_to(root)

            if ext == ".py":
                result.findings.extend(self.python.analyze(rel_path, content))
            elif ext in self.javascript.EXTENSIONS:
                result.findings.extend(self.javascript.analyze(rel_path, content))
            elif ext in self.html.EXTENSIONS:
                result.findings.extend(self.html.analyze(rel_path, content))
            elif ext == ".css":
                result.findings.extend(self._scan_css(rel_path, content))

        return result

    def _scan_css(self, file_path: Path, content: str) -> list[Finding]:
        findings: list[Finding] = []
        if "expression(" in content.lower():
            findings.append(
                Finding(
                    category="input_security",
                    title="CSS expression() usage",
                    description="Legacy IE CSS expressions can enable script execution.",
                    severity="low",
                    file_path=str(file_path),
                    line_number=1,
                    recommendation="Remove expression() from stylesheets.",
                )
            )
        return findings
