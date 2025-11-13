#!/usr/bin/env python3
"""
Flask backend API for Forensic Extractor Web UI
"""
import os
import json
import sqlite3
import csv
import subprocess
from pathlib import Path
from datetime import datetime
from flask import Flask, jsonify, render_template, request, send_file
from flask_cors import CORS
import logging
import sys

app = Flask(__name__)
CORS(app)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Configuration (workspace-agnostic)
PROJECT_ROOT = Path(__file__).resolve().parents[1]
BACKEND_DIR = PROJECT_ROOT / "backend"
OUTPUT_DIR = PROJECT_ROOT / "output"
REPORTS_DB = BACKEND_DIR / "forensic_reports.db"

# Ensure project root on sys.path for module imports
if str(PROJECT_ROOT) not in sys.path:
    sys.path.append(str(PROJECT_ROOT))

# Import report utilities
from backend.report_generator import (
    generate_and_store_report,
    get_latest_report,
    generate_pdf,
)

class ForensicDataManager:
    def __init__(self, output_dir):
        self.output_dir = output_dir
    
    def get_cases(self):
        """Get list of all cases"""
        cases = []
        if self.output_dir.exists():
            for case_dir in self.output_dir.iterdir():
                if case_dir.is_dir():
                    case_info = self.get_case_info(case_dir)
                    cases.append(case_info)
        return sorted(cases, key=lambda x: x['last_modified'], reverse=True)
    
    def get_case_info(self, case_dir):
        """Get basic information about a case"""
        case_id = case_dir.name
        artifacts_dir = case_dir / 'artifacts'
        
        # Count artifacts
        artifact_counts = {}
        if artifacts_dir.exists():
            for artifact_type in artifacts_dir.iterdir():
                if artifact_type.is_dir():
                    count = len(list(artifact_type.rglob('*')))
                    artifact_counts[artifact_type.name] = count
        
        # Get file counts
        normal_count = len(list((case_dir / 'normal').rglob('*'))) if (case_dir / 'normal').exists() else 0
        hidden_count = len(list((case_dir / 'hidden').rglob('*'))) if (case_dir / 'hidden').exists() else 0
        deleted_count = len(list((case_dir / 'deleted').rglob('*'))) if (case_dir / 'deleted').exists() else 0
        recovered_count = len(list((case_dir / 'recovered').rglob('*'))) if (case_dir / 'recovered').exists() else 0
        
        # Get suspicious files count
        suspicious_count = 0
        suspicious_file = case_dir / 'suspicious_files.txt'
        if suspicious_file.exists():
            with open(suspicious_file, 'r') as f:
                suspicious_count = len(f.readlines())
        
        # Get timeline info
        timeline_file = artifacts_dir / 'timeline' / 'timeline.json'
        timeline_count = 0
        if timeline_file.exists():
            with open(timeline_file, 'r') as f:
                timeline_data = json.load(f)
                timeline_count = len(timeline_data)
        
        # Get anomalies count
        anomalies_count = 0
        anomalies_file = artifacts_dir / 'timeline' / 'anomalies.txt'
        if anomalies_file.exists():
            with open(anomalies_file, 'r') as f:
                anomalies_count = len(f.readlines())
        
        return {
            'case_id': case_id,
            'name': case_id.replace('_', ' ').title(),
            'last_modified': datetime.fromtimestamp(case_dir.stat().st_mtime).isoformat(),
            'artifact_counts': artifact_counts,
            'file_counts': {
                'normal': normal_count,
                'hidden': hidden_count,
                'deleted': deleted_count,
                'recovered': recovered_count
            },
            'suspicious_count': suspicious_count,
            'timeline_count': timeline_count,
            'anomalies_count': anomalies_count
        }
    
    def delete_case(self, case_id):
        """Delete a case and all its data"""
        case_dir = self.output_dir / case_id
        if not case_dir.exists():
            return False, f"Case {case_id} not found"
        
        try:
            import shutil
            shutil.rmtree(case_dir)
            logger.info(f"Successfully deleted case: {case_id}")
            return True, f"Case {case_id} deleted successfully"
        except Exception as e:
            logger.error(f"Error deleting case {case_id}: {e}")
            return False, f"Error deleting case: {str(e)}"
    
    def get_case_details(self, case_id):
        """Get detailed information about a specific case"""
        case_dir = self.output_dir / case_id
        if not case_dir.exists():
            return None
        
        case_info = self.get_case_info(case_dir)
        
        # Get browser artifacts
        browser_data = self.get_browser_artifacts(case_dir)
        
        # Get chat artifacts
        chat_data = self.get_chat_artifacts(case_dir)
        
        # Get timeline data
        timeline_data = self.get_timeline_data(case_dir)
        
        # Get suspicious files
        suspicious_files = self.get_suspicious_files(case_dir)
        
        # Get deleted files
        deleted_files = self.get_deleted_files(case_dir)
        
        return {
            **case_info,
            'browser_data': browser_data,
            'chat_data': chat_data,
            'timeline_data': timeline_data,
            'suspicious_files': suspicious_files,
            'deleted_files': deleted_files
        }
    
    def get_browser_artifacts(self, case_dir):
        """Extract browser history data"""
        browser_data = {'firefox': [], 'chrome': []}
        artifacts_dir = case_dir / 'artifacts' / 'browser'
        
        if not artifacts_dir.exists():
            return browser_data
        
        # Firefox data
        firefox_csv = artifacts_dir / 'firefox_history_user1.csv'
        if firefox_csv.exists():
            with open(firefox_csv, 'r') as f:
                reader = csv.DictReader(f)
                browser_data['firefox'] = list(reader)[:100]  # Limit to 100 entries
        
        # Chrome data
        chrome_csv = artifacts_dir / 'chrome_history_user1.csv'
        if chrome_csv.exists():
            with open(chrome_csv, 'r') as f:
                reader = csv.DictReader(f)
                browser_data['chrome'] = list(reader)[:100]  # Limit to 100 entries
        
        return browser_data
    
    def get_chat_artifacts(self, case_dir):
        """Extract chat data"""
        chat_data = {'whatsapp': [], 'telegram': []}
        artifacts_dir = case_dir / 'artifacts' / 'chat'
        
        if not artifacts_dir.exists():
            return chat_data
        
        # WhatsApp data
        whatsapp_csv = artifacts_dir / 'whatsapp_messages_user1.csv'
        if whatsapp_csv.exists():
            with open(whatsapp_csv, 'r') as f:
                reader = csv.DictReader(f)
                chat_data['whatsapp'] = list(reader)[:50]  # Limit to 50 entries
        
        return chat_data
    
    def get_timeline_data(self, case_dir):
        """Get timeline data"""
        timeline_file = case_dir / 'artifacts' / 'timeline' / 'timeline.json'
        if not timeline_file.exists():
            return []
        
        with open(timeline_file, 'r') as f:
            timeline_data = json.load(f)
        
        # Sort by modified date and limit to recent entries
        timeline_data.sort(key=lambda x: x['modified'], reverse=True)
        return timeline_data[:200]  # Limit to 200 entries
    
    def get_suspicious_files(self, case_dir):
        """Get suspicious files list"""
        suspicious_file = case_dir / 'suspicious_files.txt'
        if not suspicious_file.exists():
            return []
        
        with open(suspicious_file, 'r') as f:
            return [line.strip() for line in f.readlines() if line.strip()]
    
    def get_deleted_files(self, case_dir):
        """Get deleted files list"""
        deleted_file = case_dir / 'deleted_files.txt'
        if not deleted_file.exists():
            return []
        
        with open(deleted_file, 'r') as f:
            return [line.strip() for line in f.readlines() if line.strip()]

# Initialize data manager
data_manager = ForensicDataManager(OUTPUT_DIR)

@app.route('/')
def index():
    """Serve the main dashboard"""
    default_image_path = str((BACKEND_DIR / 'fake_forensic_image.dd').resolve())
    default_output_dir = str(OUTPUT_DIR.resolve())
    return render_template('index.html', default_image_path=default_image_path, default_output_dir=default_output_dir)

@app.route('/api/cases')
def get_cases():
    """Get list of all cases"""
    try:
        cases = data_manager.get_cases()
        return jsonify({'success': True, 'cases': cases})
    except Exception as e:
        logger.error(f"Error getting cases: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/cases/<case_id>')
def get_case_details(case_id):
    """Get detailed information about a specific case"""
    try:
        case_details = data_manager.get_case_details(case_id)
        if case_details is None:
            return jsonify({'success': False, 'error': 'Case not found'}), 404
        
        return jsonify({'success': True, 'case': case_details})
    except Exception as e:
        logger.error(f"Error getting case details for {case_id}: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/cases/<case_id>/artifacts/<artifact_type>')
def get_artifacts(case_id, artifact_type):
    """Get artifacts of a specific type for a case"""
    try:
        case_dir = OUTPUT_DIR / case_id
        artifacts_dir = case_dir / 'artifacts' / artifact_type
        
        if not artifacts_dir.exists():
            return jsonify({'success': False, 'error': 'Artifact type not found'}), 404
        
        artifacts = []
        for file_path in artifacts_dir.rglob('*'):
            if file_path.is_file():
                artifacts.append({
                    'name': file_path.name,
                    'path': str(file_path.relative_to(case_dir)),
                    'size': file_path.stat().st_size,
                    'modified': datetime.fromtimestamp(file_path.stat().st_mtime).isoformat()
                })
        
        return jsonify({'success': True, 'artifacts': artifacts})
    except Exception as e:
        logger.error(f"Error getting artifacts for {case_id}/{artifact_type}: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/cases/<case_id>/files/<path:file_path>')
def get_file_content(case_id, file_path):
    """Get content of a specific file"""
    try:
        full_path = OUTPUT_DIR / case_id / file_path
        if not full_path.exists() or not full_path.is_file():
            return jsonify({'success': False, 'error': 'File not found'}), 404
        
        # For text files, return content
        if full_path.suffix in ['.txt', '.csv', '.json', '.log']:
            with open(full_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            return jsonify({'success': True, 'content': content, 'type': 'text'})
        
        # For binary files, return file info
        return jsonify({
            'success': True, 
            'type': 'binary',
            'size': full_path.stat().st_size,
            'name': full_path.name
        })
    except Exception as e:
        logger.error(f"Error getting file content for {case_id}/{file_path}: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/cases/<case_id>/download/<path:file_path>')
def download_file(case_id, file_path):
    """Download a file"""
    try:
        full_path = OUTPUT_DIR / case_id / file_path
        if not full_path.exists():
            return jsonify({'success': False, 'error': 'File not found'}), 404
        
        return send_file(full_path, as_attachment=True)
    except Exception as e:
        logger.error(f"Error downloading file {case_id}/{file_path}: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/run-extraction', methods=['POST'])
def run_extraction():
    """Run forensic extraction"""
    try:
        data = request.get_json()
        case_id = data.get('case_id', 'new_case')
        image_path = data.get('image_path', '/home/kali/fresh 1/backend/fake_forensic_image.dd')
        
        # Ensure backend dependencies are installed
        logger.info("Checking backend dependencies...")
        install_cmd = f"cd '{BACKEND_DIR}' && . venv/bin/activate && pip install -r requirements.txt"
        install_result = subprocess.run(install_cmd, shell=True, capture_output=True, text=True, executable='/bin/bash')
        
        if install_result.returncode != 0:
            logger.warning(f"Dependency installation had issues: {install_result.stderr}")
        
        # Run the forensic extractor
        cmd = f"cd '{BACKEND_DIR}' && . venv/bin/activate && python3 forensic_extractor_v3.py --image '{image_path}' --output '{OUTPUT_DIR}' --case-id '{case_id}'"
        
        logger.info(f"Running extraction command: {cmd}")
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, executable='/bin/bash')
        
        if result.returncode == 0:
            # Attempt to generate and store a report automatically
            try:
                _ = generate_and_store_report(OUTPUT_DIR, case_id, REPORTS_DB)
                logger.info(f"Report generated for case {case_id}")
            except Exception as rep_err:
                logger.warning(f"Report generation failed for {case_id}: {rep_err}")
            return jsonify({'success': True, 'message': 'Extraction completed successfully'})
        else:
            logger.error(f"Extraction failed: {result.stderr}")
            return jsonify({'success': False, 'error': result.stderr}), 500
            
    except Exception as e:
        logger.error(f"Error running extraction: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/cases/<case_id>', methods=['DELETE'])
def delete_case(case_id):
    """Delete a case and all its data"""
    try:
        data_manager = ForensicDataManager(OUTPUT_DIR)
        success, message = data_manager.delete_case(case_id)
        
        if success:
            return jsonify({'success': True, 'message': message})
        else:
            return jsonify({'success': False, 'error': message}), 404
    except Exception as e:
        logger.error(f"Error deleting case {case_id}: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/browse/<path:subpath>')
def browse_path(subpath):
    """Browse a path in the output directory"""
    try:
        # Prevent directory traversal attacks
        safe_path = Path(subpath).resolve()
        if OUTPUT_DIR.resolve() not in safe_path.parents and safe_path != OUTPUT_DIR.resolve():
            return jsonify({'success': False, 'error': 'Access denied'}), 403

        browse_dir = OUTPUT_DIR / subpath
        
        if not browse_dir.exists() or not browse_dir.is_dir():
            return jsonify({'success': False, 'error': 'Directory not found'}), 404
            
        items = []
        for item in browse_dir.iterdir():
            items.append({
                'name': item.name,
                'type': 'directory' if item.is_dir() else 'file',
                'path': str(item.relative_to(OUTPUT_DIR))
            })
            
        return jsonify({'success': True, 'items': items, 'path': subpath})
    except Exception as e:
        logger.error(f"Error browsing path {subpath}: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


# -----------------------------
# Report Endpoints
# -----------------------------

@app.route('/api/cases/<case_id>/report')
def api_get_report(case_id):
    """Return latest report for a case as JSON."""
    try:
        report = get_latest_report(OUTPUT_DIR, case_id, REPORTS_DB)
        if not report:
            # Try to generate if missing
            try:
                report = generate_and_store_report(OUTPUT_DIR, case_id, REPORTS_DB)
            except Exception as gen_err:
                logger.warning(f"Auto-generate report failed for {case_id}: {gen_err}")
        if not report:
            return jsonify({'success': False, 'error': 'Report not found'}), 404
        return jsonify({'success': True, 'report': report})
    except Exception as e:
        logger.error(f"Error fetching report for {case_id}: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/cases/<case_id>/report/download')
def api_download_report_pdf(case_id):
    """Generate (if needed) and download the PDF version of the latest report."""
    try:
        report = get_latest_report(OUTPUT_DIR, case_id, REPORTS_DB)
        if not report:
            report = generate_and_store_report(OUTPUT_DIR, case_id, REPORTS_DB)
        if not report:
            return jsonify({'success': False, 'error': 'Report not available'}), 404

        pdf_path = OUTPUT_DIR / case_id / 'report.pdf'
        generate_pdf(report, pdf_path)
        return send_file(str(pdf_path), as_attachment=True, download_name=f'{case_id}_report.pdf')
    except Exception as e:
        logger.error(f"Error generating/downloading PDF for {case_id}: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5004)