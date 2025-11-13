import json
import sqlite3
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Tuple

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib import colors


def _safe_read_json(path: Path):
    try:
        with open(path, 'r', encoding='utf-8', errors='ignore') as f:
            return json.load(f)
    except Exception:
        return None


def _read_lines(path: Path):
    try:
        with open(path, 'r', encoding='utf-8', errors='ignore') as f:
            return [line.strip() for line in f.readlines() if line.strip()]
    except Exception:
        return []


def _count_files_in_dir(path: Path) -> int:
    if not path.exists():
        return 0
    return sum(1 for p in path.rglob('*') if p.is_file())


def _artifact_counts(artifacts_dir: Path) -> Dict[str, int]:
    counts: Dict[str, int] = {}
    if not artifacts_dir.exists():
        return counts
    for child in artifacts_dir.iterdir():
        if child.is_dir():
            counts[child.name] = _count_files_in_dir(child)
    return counts


def _timeline_summary(timeline_path: Path) -> Dict[str, Any]:
    data = _safe_read_json(timeline_path) or []
    if not isinstance(data, list) or not data:
        return {"count": 0, "first": None, "last": None}
    try:
        timestamps = [
            ts for ts in (
                item.get('modified') or item.get('created') or item.get('accessed')
                for item in data
            ) if ts
        ]
        timestamps.sort()
        return {
            "count": len(data),
            "first": timestamps[0] if timestamps else None,
            "last": timestamps[-1] if timestamps else None,
        }
    except Exception:
        return {"count": len(data), "first": None, "last": None}


def _ensure_db(db_path: Path):
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path))
    try:
        cur = conn.cursor()
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS reports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                case_id TEXT,
                timestamp TEXT,
                report_json TEXT
            );
            """
        )
        conn.commit()
    finally:
        conn.close()


def _insert_report(db_path: Path, case_id: str, report: Dict[str, Any]):
    conn = sqlite3.connect(str(db_path))
    try:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO reports (case_id, timestamp, report_json) VALUES (?, ?, ?)",
            (case_id, report['timestamp'], json.dumps(report)),
        )
        conn.commit()
    finally:
        conn.close()


def _get_latest_report(db_path: Path, case_id: str):
    if not db_path.exists():
        return None
    conn = sqlite3.connect(str(db_path))
    try:
        cur = conn.cursor()
        cur.execute(
            "SELECT report_json FROM reports WHERE case_id = ? ORDER BY id DESC LIMIT 1",
            (case_id,),
        )
        row = cur.fetchone()
        return json.loads(row[0]) if row else None
    finally:
        conn.close()


def generate_report(case_dir: Path, case_id: str) -> Dict[str, Any]:
    now = datetime.utcnow().isoformat()
    artifacts_dir = case_dir / 'artifacts'

    artifact_counts = _artifact_counts(artifacts_dir)

    normal_count = _count_files_in_dir(case_dir / 'normal')
    hidden_count = _count_files_in_dir(case_dir / 'hidden')
    deleted_count = _count_files_in_dir(case_dir / 'deleted')
    recovered_count = _count_files_in_dir(case_dir / 'recovered')

    suspicious_files = _read_lines(case_dir / 'suspicious_files.txt')
    anomalies = _read_lines(artifacts_dir / 'timeline' / 'anomalies.txt')

    timeline_info = _timeline_summary(artifacts_dir / 'timeline' / 'timeline.json')

    total_files = normal_count + hidden_count + deleted_count + recovered_count

    report = {
        "case_id": case_id,
        "timestamp": now,
        "summary": {
            "total_files_analyzed": total_files,
            "deleted_files_count": deleted_count,
            "suspicious_files_count": len(suspicious_files),
            "anomalies_count": len(anomalies),
        },
        "file_counts": {
            "normal": normal_count,
            "hidden": hidden_count,
            "deleted": deleted_count,
            "recovered": recovered_count,
        },
        "artifact_summary": artifact_counts,
        "timeline": timeline_info,
        "suspicious_files": suspicious_files[:500],  # cap to avoid huge payloads
        "anomalies": anomalies[:500],
    }
    return report


def generate_and_store_report(output_dir: Path, case_id: str, db_path: Path) -> Dict[str, Any]:
    case_dir = output_dir / case_id
    case_dir.mkdir(parents=True, exist_ok=True)

    report = generate_report(case_dir, case_id)

    # Save JSON alongside the case
    report_json_path = case_dir / 'report.json'
    with open(report_json_path, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2)

    # Store in SQLite
    _ensure_db(db_path)
    _insert_report(db_path, case_id, report)

    return report


def get_latest_report(output_dir: Path, case_id: str, db_path: Path):
    # Prefer DB if available; fallback to file
    rep = _get_latest_report(db_path, case_id)
    if rep:
        return rep
    file_path = output_dir / case_id / 'report.json'
    if file_path.exists():
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            return None
    return None


def generate_pdf(report: Dict[str, Any], pdf_path: Path):
    pdf_path.parent.mkdir(parents=True, exist_ok=True)

    doc = SimpleDocTemplate(str(pdf_path), pagesize=A4, leftMargin=20*mm, rightMargin=20*mm, topMargin=20*mm, bottomMargin=20*mm)
    styles = getSampleStyleSheet()
    elements = []

    title = f"Forensic Report ? Case {report.get('case_id', '')}"
    timestamp = report.get('timestamp', '')

    elements.append(Paragraph(title, styles['Title']))
    elements.append(Paragraph(f"Generated: {timestamp}", styles['Normal']))
    elements.append(Spacer(1, 8))

    # Summary
    elements.append(Paragraph("Case Summary", styles['Heading2']))
    summary = report.get('summary', {})
    file_counts = report.get('file_counts', {})

    summary_lines = [
        f"Total files analyzed: {summary.get('total_files_analyzed', 0)}",
        f"Deleted files: {summary.get('deleted_files_count', 0)}",
        f"Suspicious files: {summary.get('suspicious_files_count', 0)}",
        f"Anomalies detected: {summary.get('anomalies_count', 0)}",
    ]
    for line in summary_lines:
        elements.append(Paragraph(line, styles['Normal']))
    elements.append(Spacer(1, 6))

    # File counts
    elements.append(Paragraph("File Counts", styles['Heading2']))
    for k in ["normal", "hidden", "deleted", "recovered"]:
        elements.append(Paragraph(f"{k.title()}: {file_counts.get(k, 0)}", styles['Normal']))
    elements.append(Spacer(1, 6))

    # Artifact summary
    elements.append(Paragraph("Artifacts", styles['Heading2']))
    artifact_summary = report.get('artifact_summary', {})
    if artifact_summary:
        for k, v in sorted(artifact_summary.items()):
            elements.append(Paragraph(f"{k.title()}: {v}", styles['Normal']))
    else:
        elements.append(Paragraph("No artifacts found.", styles['Normal']))
    elements.append(Spacer(1, 6))

    # Timeline
    elements.append(Paragraph("Timeline", styles['Heading2']))
    tl = report.get('timeline', {})
    elements.append(Paragraph(f"Entries: {tl.get('count', 0)}", styles['Normal']))
    elements.append(Paragraph(f"First timestamp: {tl.get('first', 'N/A')}", styles['Normal']))
    elements.append(Paragraph(f"Last timestamp: {tl.get('last', 'N/A')}", styles['Normal']))
    elements.append(Spacer(1, 6))

    # Anomalies (short)
    elements.append(Paragraph("Anomalies (first 20)", styles['Heading2']))
    for line in (report.get('anomalies') or [])[:20]:
        elements.append(Paragraph(line, styles['Normal']))

    doc.build(elements)

    return str(pdf_path)
