import shutil
import tempfile
import uuid
from datetime import datetime, timezone
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.db_models import Scan, ScanStatus, User, Vulnerability
from app.remediation.patch_export import build_patched_zip
from app.scanner.engine import SecurityScanEngine
from app.scanner.findings import Finding
from app.scanner.zip_extractor import ZipExtractionError, secure_extract_zip
from app.scoring.engine import SecurityScoringEngine
from app.websocket.manager import ws_manager

UPLOAD_DIR = Path(tempfile.gettempdir()) / "sentinel_uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

scan_engine = SecurityScanEngine()
scoring_engine = SecurityScoringEngine()


def _finding_to_vuln(scan_id: uuid.UUID, f: Finding) -> Vulnerability:
    return Vulnerability(
        scan_id=scan_id,
        category=f.category,
        title=f.title,
        description=f.description,
        severity=f.severity,
        file_path=f.file_path,
        line_number=f.line_number,
        code_snippet=f.code_snippet,
        recommendation=f.recommendation,
        auto_fixable=f.auto_fixable,
        fixed_code=f.fixed_code,
        cwe_id=f.cwe_id,
    )


async def _emit(scan_id: str, msg_type: str, progress: int | None = None, **kwargs) -> None:
    payload = {"type": msg_type, "scan_id": scan_id, "progress": progress, **kwargs}
    await ws_manager.broadcast(scan_id, payload)


async def run_scan(db: AsyncSession, scan_id: uuid.UUID, zip_path: Path) -> None:
    result = await db.execute(select(Scan).where(Scan.id == scan_id))
    scan = result.scalar_one()
    sid = str(scan_id)
    extract_dir = UPLOAD_DIR / sid
    source_text = ""

    try:
        scan.status = ScanStatus.EXTRACTING
        await db.flush()
        await _emit(sid, "status", 10, message="Extracting ZIP securely...")

        secure_extract_zip(zip_path, extract_dir)
        await _emit(sid, "status", 25, message="ZIP extracted. Starting analysis...")

        scan.status = ScanStatus.ANALYZING
        await db.flush()
        scan_result = scan_engine.scan_directory(extract_dir)
        scan.file_count = scan_result.files_scanned

        for path in extract_dir.rglob("*"):
            if path.is_file() and path.suffix == ".py":
                try:
                    source_text += path.read_text(encoding="utf-8", errors="ignore")[:5000]
                except OSError:
                    pass

        progress = 30
        for i, finding in enumerate(scan_result.findings):
            vuln = _finding_to_vuln(scan_id, finding)
            db.add(vuln)
            progress = min(85, 30 + int((i + 1) / max(len(scan_result.findings), 1) * 50))
            await _emit(
                sid,
                "vulnerability",
                progress,
                message=f"Detected: {finding.title}",
                vulnerability={
                    "title": finding.title,
                    "severity": finding.severity,
                    "file_path": finding.file_path,
                },
            )

        await _emit(sid, "status", 90, message="Calculating security score...")
        scan.status = ScanStatus.SCORING
        fixed_count = sum(1 for f in scan_result.findings if f.auto_fixable)
        scores = scoring_engine.calculate(scan_result.findings, source_text, fixed_count)

        scan.security_score = scores["total_score"]
        scan.score_after_fix = scores["score_after_fix"]
        scan.category_scores = scores["categories"]
        scan.missing_controls = scores["missing_controls"]
        scan.status = ScanStatus.COMPLETED
        scan.completed_at = datetime.now(timezone.utc)
        await db.flush()

        await _emit(
            sid,
            "complete",
            100,
            message="Scan completed",
            score=scores["total_score"],
            score_after_fix=scores["score_after_fix"],
        )
    except ZipExtractionError as e:
        scan.status = ScanStatus.FAILED
        scan.error_message = str(e)
        await _emit(sid, "error", message=str(e))
    except Exception as e:
        scan.status = ScanStatus.FAILED
        scan.error_message = str(e)[:500]
        await _emit(sid, "error", message="Scan failed")
    finally:
        if extract_dir.exists():
            shutil.rmtree(extract_dir, ignore_errors=True)
        if zip_path.exists():
            zip_path.unlink(missing_ok=True)


async def get_scan_with_vulns(db: AsyncSession, scan_id: uuid.UUID, user: User) -> Scan | None:
    q = select(Scan).options(selectinload(Scan.vulnerabilities)).where(Scan.id == scan_id)
    if user.role.value != "admin":
        q = q.where(Scan.owner_id == user.id)
    result = await db.execute(q)
    return result.scalar_one_or_none()


def get_patched_zip_bytes(extract_dir: Path, findings: list[Finding]) -> bytes:
    return build_patched_zip(extract_dir, findings)
