import json
import re
from pathlib import Path

from app.scanner.findings import Finding

# Known vulnerable version patterns (MVP static advisory list)
KNOWN_VULN_PACKAGES = {
    "lodash": {"below": "4.17.21", "cve": "CVE-2021-23337", "severity": "high"},
    "axios": {"below": "1.6.0", "cve": "CVE-2023-45857", "severity": "medium"},
    "django": {"below": "4.2.10", "cve": "CVE-2024-24680", "severity": "high"},
    "flask": {"below": "2.3.3", "cve": "CVE-2023-30861", "severity": "medium"},
    "express": {"below": "4.19.2", "cve": "CVE-2024-29041", "severity": "medium"},
}


def _parse_version(v: str) -> tuple[int, ...]:
    parts = re.findall(r"\d+", v)
    return tuple(int(p) for p in parts[:3]) if parts else (0,)


def _version_lt(current: str, threshold: str) -> bool:
    return _parse_version(current) < _parse_version(threshold)


class DependencyAnalyzer:
    def analyze_directory(self, root: Path) -> list[Finding]:
        findings: list[Finding] = []
        for pkg_file in root.rglob("package.json"):
            if "node_modules" in pkg_file.parts:
                continue
            findings.extend(self._scan_package_json(pkg_file))

        for req_file in root.rglob("requirements.txt"):
            findings.extend(self._scan_requirements(req_file))

        return findings

    def _scan_package_json(self, path: Path) -> list[Finding]:
        findings: list[Finding] = []
        try:
            data = json.loads(path.read_text(encoding="utf-8", errors="ignore"))
        except json.JSONDecodeError:
            return findings

        deps = {**data.get("dependencies", {}), **data.get("devDependencies", {})}
        for name, version in deps.items():
            clean = version.lstrip("^~>=<")
            info = KNOWN_VULN_PACKAGES.get(name)
            if info and _version_lt(clean, info["below"]):
                findings.append(
                    Finding(
                        category="dependency_security",
                        title=f"Vulnerable dependency: {name}",
                        description=f"{name}@{clean} is below recommended {info['below']} ({info['cve']}).",
                        severity=info["severity"],
                        file_path=str(path),
                        line_number=1,
                        recommendation=f"Upgrade {name} to >= {info['below']}.",
                        cwe_id="CWE-1035",
                    )
                )
        return findings

    def _scan_requirements(self, path: Path) -> list[Finding]:
        findings: list[Finding] = []
        for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            match = re.match(r"^([a-zA-Z0-9_-]+)==([0-9.]+)", line)
            if not match:
                continue
            name, version = match.group(1).lower(), match.group(2)
            info = KNOWN_VULN_PACKAGES.get(name)
            if info and _version_lt(version, info["below"]):
                findings.append(
                    Finding(
                        category="dependency_security",
                        title=f"Vulnerable dependency: {name}",
                        description=f"{name}=={version} is below recommended {info['below']}.",
                        severity=info["severity"],
                        file_path=str(path),
                        line_number=1,
                        recommendation=f"Upgrade {name} to >= {info['below']}.",
                        cwe_id="CWE-1035",
                    )
                )
        return findings
