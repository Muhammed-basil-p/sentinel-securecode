import csv
import io

from app.scanner.findings import Finding


def generate_csv_export(findings: list[Finding]) -> str:
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(
        ["id", "severity", "category", "title", "file_path", "line_number", "cwe_id", "description", "recommendation"]
    )
    for i, f in enumerate(findings, 1):
        writer.writerow(
            [
                i,
                f.severity,
                f.category,
                f.title,
                f.file_path,
                f.line_number,
                f.cwe_id or "",
                f.description,
                f.recommendation or "",
            ]
        )
    return output.getvalue()
