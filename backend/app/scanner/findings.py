from dataclasses import dataclass, field


@dataclass
class Finding:
    category: str
    title: str
    description: str
    severity: str  # critical, high, medium, low, info
    file_path: str
    line_number: int = 1
    code_snippet: str | None = None
    recommendation: str | None = None
    auto_fixable: bool = False
    fixed_code: str | None = None
    cwe_id: str | None = None


@dataclass
class ScanResult:
    findings: list[Finding] = field(default_factory=list)
    files_scanned: int = 0
    supported_extensions: set[str] = field(default_factory=set)
