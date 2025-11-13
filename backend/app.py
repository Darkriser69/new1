from pathlib import Path
from flask import Blueprint, jsonify, send_file

from .report_generator import (
    generate_and_store_report,
    get_latest_report,
    generate_pdf,
)


def create_report_blueprint(output_dir: Path, db_path: Path) -> Blueprint:
    bp = Blueprint('reports', __name__)

    @bp.get('/api/cases/<case_id>/report')
    def get_report(case_id: str):
        try:
            report = get_latest_report(output_dir, case_id, db_path)
            if not report:
                report = generate_and_store_report(output_dir, case_id, db_path)
            if not report:
                return jsonify({'success': False, 'error': 'Report not found'}), 404
            return jsonify({'success': True, 'report': report})
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)}), 500

    @bp.get('/api/cases/<case_id>/report/download')
    def download_report(case_id: str):
        try:
            report = get_latest_report(output_dir, case_id, db_path)
            if not report:
                report = generate_and_store_report(output_dir, case_id, db_path)
            if not report:
                return jsonify({'success': False, 'error': 'Report not available'}), 404
            pdf_path = output_dir / case_id / 'report.pdf'
            generate_pdf(report, pdf_path)
            return send_file(str(pdf_path), as_attachment=True, download_name=f'{case_id}_report.pdf')
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)}), 500

    return bp
