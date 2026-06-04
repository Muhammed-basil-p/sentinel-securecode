import os
import zipfile
from pathlib import Path

MAX_EXTRACT_SIZE = 200 * 1024 * 1024  # 200MB uncompressed
MAX_FILES = 5000
BLOCKED_EXTENSIONS = {".exe", ".dll", ".so", ".dylib", ".bat", ".cmd", ".ps1", ".sh"}


class ZipExtractionError(Exception):
    pass


def _is_safe_path(base: Path, target: Path) -> bool:
    try:
        target.resolve().relative_to(base.resolve())
        return True
    except ValueError:
        return False


def secure_extract_zip(zip_path: Path, dest_dir: Path) -> list[Path]:
    """Extract ZIP with path traversal protection and size limits."""
    dest_dir.mkdir(parents=True, exist_ok=True)
    extracted: list[Path] = []
    total_size = 0
    file_count = 0

    if not zipfile.is_zipfile(zip_path):
        raise ZipExtractionError("Invalid or corrupted ZIP file")

    with zipfile.ZipFile(zip_path, "r") as zf:
        for info in zf.infolist():
            if info.is_dir():
                continue

            file_count += 1
            if file_count > MAX_FILES:
                raise ZipExtractionError(f"ZIP exceeds maximum file count ({MAX_FILES})")

            total_size += info.file_size
            if total_size > MAX_EXTRACT_SIZE:
                raise ZipExtractionError("ZIP exceeds maximum uncompressed size")

            member_name = info.filename.replace("\\", "/")
            if member_name.startswith("/") or ".." in member_name.split("/"):
                raise ZipExtractionError(f"Path traversal detected: {info.filename}")

            target = dest_dir / member_name
            if not _is_safe_path(dest_dir, target):
                raise ZipExtractionError(f"Unsafe path: {info.filename}")

            if target.suffix.lower() in BLOCKED_EXTENSIONS:
                continue

            target.parent.mkdir(parents=True, exist_ok=True)
            with zf.open(info) as src, open(target, "wb") as dst:
                dst.write(src.read())
            extracted.append(target)

    return extracted
