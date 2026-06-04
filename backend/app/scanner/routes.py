import asyncio
import uuid
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, File, Form, HTTPException, UploadFile, WebSocket, WebSocketDisconnect
from fastapi.responses import Response, StreamingResponse
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.auth.dependencies import get_current_user, require_role
from app.config import settings
from app.database import AsyncSessionLocal, get_db
from app.models.db_models import Scan, ScanStatus, User, UserRole, Vulnerability
from app.models.schemas import ScanResponse, ScanSummary, ScoreBreakdown
from app.reports.csv_export import generate_csv_export
from app.reports.pdf_report import generate_pdf_report
from app.scanner.findings import Finding
from app.scanner.service import UPLOAD_DIR, run_scan
from app.websocket.manager import ws_manager

router = APIRouter(prefix="/scans", tags=["Scans"])

_rate_limit: dict[str, list[datetime]] = defaultdict(list)


def _check_rate_limit(user_id: str) -> None:
    now = datetime.now(timezone.utc)
    window_start = now - timedelta(hours=1)
    _rate_limit[user_id] = [t for t in _rate_limit[user_id] if t > window_start]
    if len(_rate_limit[user_id]) >= settings.scan_rate_limit_per_hour:
        raise HTTPException(status_code=429, detail="Scan rate limit exceeded")
    _rate_limit[user_id].append(now)


@router.post("/upload", response_model=ScanSummary, status_code=202)
async def upload_scan(
    background_tasks: BackgroundTasks,
    user: Annotated[User, Depends(require_role(UserRole.SECURITY_ANALYST))],
    db: Annotated[AsyncSession, Depends(get_db)],
    file: UploadFile = File(...),
    project_name: str = Form(...),
):
    _check_rate_limit(str(user.id))

    if not file.filename or not file.filename.lower().endswith(".zip"):
        raise HTTPException(status_code=400, detail="Only ZIP files are allowed")

    content = await file.read()
    max_bytes = settings.upload_max_mb * 1024 * 1024
    if len(content) > max_bytes:
        raise HTTPException(status_code=400, detail=f"File exceeds {settings.upload_max_mb}MB limit")

    if content[:2] != b"PK":
        raise HTTPException(status_code=400, detail="Invalid ZIP file signature")

    scan = Scan(owner_id=user.id, project_name=project_name[:255], status=ScanStatus.PENDING)
    db.add(scan)
    await db.flush()

    zip_path = UPLOAD_DIR / f"{scan.id}.zip"
    zip_path.write_bytes(content)

    async def _run():
        async with AsyncSessionLocal() as session:
            await run_scan(session, scan.id, zip_path)
            await session.commit()

    background_tasks.add_task(_run)

    return ScanSummary(
        id=scan.id,
        project_name=scan.project_name,
        status=scan.status,
        security_score=None,
        score_after_fix=None,
        file_count=0,
        created_at=scan.created_at,
    )


@router.get("", response_model=list[ScanSummary])
async def list_scans(
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
    limit: int = 50,
):
    q = select(Scan).order_by(Scan.created_at.desc()).limit(limit)
    if user.role != UserRole.ADMIN:
        q = q.where(Scan.owner_id == user.id)

    scans = (await db.execute(q)).scalars().all()
    summaries: list[ScanSummary] = []
    for s in scans:
        vc = await db.scalar(
            select(func.count()).select_from(Vulnerability).where(Vulnerability.scan_id == s.id)
        )
        summaries.append(
            ScanSummary(
                id=s.id,
                project_name=s.project_name,
                status=s.status,
                security_score=s.security_score,
                score_after_fix=s.score_after_fix,
                file_count=s.file_count,
                vulnerability_count=vc or 0,
                created_at=s.created_at,
            )
        )
    return summaries


@router.get("/{scan_id}", response_model=ScanResponse)
async def get_scan(
    scan_id: uuid.UUID,
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    result = await db.execute(
        select(Scan).options(selectinload(Scan.vulnerabilities)).where(Scan.id == scan_id)
    )
    scan = result.scalar_one_or_none()
    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found")
    if user.role != UserRole.ADMIN and scan.owner_id != user.id:
        raise HTTPException(status_code=403, detail="Access denied")
    return scan


@router.get("/{scan_id}/score", response_model=ScoreBreakdown)
async def get_score(
    scan_id: uuid.UUID,
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    result = await db.execute(select(Scan).where(Scan.id == scan_id))
    scan = result.scalar_one_or_none()
    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found")
    if user.role != UserRole.ADMIN and scan.owner_id != user.id:
        raise HTTPException(status_code=403, detail="Access denied")
    return ScoreBreakdown(
        total_score=scan.security_score or 0,
        score_after_fix=scan.score_after_fix,
        categories=scan.category_scores or {},
        missing_controls=scan.missing_controls or [],
        improvement_potential=(scan.score_after_fix or 0) - (scan.security_score or 0),
    )


@router.get("/{scan_id}/export/pdf")
async def export_pdf(
    scan_id: uuid.UUID,
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    result = await db.execute(
        select(Scan).options(selectinload(Scan.vulnerabilities)).where(Scan.id == scan_id)
    )
    scan = result.scalar_one_or_none()
    if not scan:
        raise HTTPException(status_code=404)
    if user.role != UserRole.ADMIN and scan.owner_id != user.id:
        raise HTTPException(status_code=403)

    findings = [
        Finding(
            category=v.category,
            title=v.title,
            description=v.description,
            severity=v.severity,
            file_path=v.file_path,
            line_number=v.line_number,
            code_snippet=v.code_snippet,
            recommendation=v.recommendation,
            cwe_id=v.cwe_id,
        )
        for v in scan.vulnerabilities
    ]
    pdf = generate_pdf_report(
        scan.project_name,
        scan.security_score or 0,
        scan.score_after_fix,
        findings,
        scan.missing_controls or [],
    )
    return Response(
        content=pdf,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="sentinel-report-{scan_id}.pdf"'},
    )


@router.get("/{scan_id}/export/csv")
async def export_csv(
    scan_id: uuid.UUID,
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    result = await db.execute(
        select(Scan).options(selectinload(Scan.vulnerabilities)).where(Scan.id == scan_id)
    )
    scan = result.scalar_one_or_none()
    if not scan:
        raise HTTPException(status_code=404)
    if user.role != UserRole.ADMIN and scan.owner_id != user.id:
        raise HTTPException(status_code=403)

    findings = [
        Finding(
            category=v.category,
            title=v.title,
            description=v.description,
            severity=v.severity,
            file_path=v.file_path,
            line_number=v.line_number,
            recommendation=v.recommendation,
            cwe_id=v.cwe_id,
        )
        for v in scan.vulnerabilities
    ]
    csv_data = generate_csv_export(findings)
    return StreamingResponse(
        iter([csv_data]),
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="vulnerabilities-{scan_id}.csv"'},
    )


@router.websocket("/ws/{scan_id}")
async def scan_websocket(websocket: WebSocket, scan_id: str):
    await ws_manager.connect(scan_id, websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        ws_manager.disconnect(scan_id, websocket)
