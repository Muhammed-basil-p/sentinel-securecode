import io
import zipfile
from pathlib import Path

from app.remediation.sqli_fix import apply_fixes_to_content
from app.scanner.findings import Finding


def build_patched_zip(source_root: Path, findings: list[Finding]) -> bytes:
    """Create ZIP with auto-fixed SQL injection lines applied."""
    fixable = [f for f in findings if f.auto_fixable and f.fixed_code and f.file_path]
    fixes_by_file: dict[str, list[tuple[int, str, str]]] = {}
    for f in fixable:
        fixes_by_file.setdefault(f.file_path, []).append(
            (f.line_number, f.code_snippet or "", f.fixed_code or "")
        )

    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as zf:
        for file_path in source_root.rglob("*"):
            if not file_path.is_file():
                continue
            rel = str(file_path.relative_to(source_root)).replace("\\", "/")
            try:
                content = file_path.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue

            if rel in fixes_by_file:
                content = apply_fixes_to_content(content, fixes_by_file[rel])

            zf.writestr(rel, content)

    buffer.seek(0)
    return buffer.getvalue()
