import io
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from app.scanner.findings import Finding


def generate_pdf_report(
    project_name: str,
    security_score: float,
    score_after_fix: float | None,
    findings: list[Finding],
    missing_controls: list[str],
) -> bytes:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("Title", parent=styles["Heading1"], textColor=colors.HexColor("#1e90ff"))
    elements = [
        Paragraph("Sentinel SecureCode — Security Report", title_style),
        Spacer(1, 12),
        Paragraph(f"<b>Project:</b> {project_name}", styles["Normal"]),
        Paragraph(f"<b>Generated:</b> {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}", styles["Normal"]),
        Paragraph(f"<b>Security Score:</b> {security_score}/100", styles["Normal"]),
    ]
    if score_after_fix:
        elements.append(Paragraph(f"<b>Score After SQLi Fixes:</b> {score_after_fix}/100", styles["Normal"]))
    elements.append(Spacer(1, 16))
    elements.append(Paragraph("<b>Executive Summary</b>", styles["Heading2"]))
    elements.append(
        Paragraph(
            f"Analysis identified {len(findings)} security issues across the uploaded codebase.",
            styles["Normal"],
        )
    )
    if missing_controls:
        elements.append(Spacer(1, 8))
        elements.append(Paragraph("<b>Missing Controls</b>", styles["Heading3"]))
        for ctrl in missing_controls[:10]:
            elements.append(Paragraph(f"• {ctrl}", styles["Normal"]))

    elements.append(Spacer(1, 16))
    elements.append(Paragraph("<b>Vulnerabilities</b>", styles["Heading2"]))
    table_data = [["Severity", "Category", "Title", "File", "Line"]]
    for f in findings[:50]:
        table_data.append([f.severity, f.category, f.title[:40], f.file_path[-30:], str(f.line_number)])

    table = Table(table_data, colWidths=[60, 80, 140, 120, 40])
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2d2d2d")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ]
        )
    )
    elements.append(table)
    doc.build(elements)
    buffer.seek(0)
    return buffer.getvalue()
