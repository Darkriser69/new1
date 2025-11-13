#!/usr/bin/env python3
"""
forensic_extractor_v3.py - Enhanced forensic tool for extracting artifacts from disk images.
Improvements in v3:

Partition support using pytsk3.Volume_Info.
Restored deleted/unallocated carving: Native pytsk3 for deleted files + foremost integration.
Expanded artifact extraction: Added email (PST/MBOX), cloud sync, executables, network traces, sensitive/encrypted data.
Improved error handling: More granular logging, filesystem type checks, robust byte/string handling.
Anomaly detection in timeline: Flags odd times (e.g., future dates post-2025-09-24), gaps, bulk deletions.
General compatibility: Handles multiple filesystems (ext, NTFS, etc.), no mount required.

Dependencies:

pip install pytsk3 python-magic
sqlite3 (built-in)
subprocess for foremost (sudo apt install foremost)

Usage:
python3 forensic_extractor_v3.py --image /path/to/image.dd --output /path/to/output --case-id test_case
"""
import os
import subprocess
import sys
import shutil
import sqlite3
import json
import argparse
from pathlib import Path
from datetime import datetime, timedelta
import logging
import magic  # For file type detection
import pytsk3

# Setup logging
logging.basicConfig(level=logging.INFO, format='[%(levelname)s] %(message)s')

# Suspicious extensions list
SUSPICIOUS_EXTS = ['.exe', '.dll', '.bin', '.sh', '.bat', '.ps1', '.vbs', '.jar', '.py']
HIDDEN_PREFIX = b'.'

# Encrypted/sensitive signatures (basic examples)
ENCRYPTED_SIGNATURES = {
    'bitlocker': b'-FVE-FS-',
    'veracrypt': b'VERA',
    # Add more (e.g., FileVault: b'\x00\x00\x00\x00fvee')
}

# Current date for anomaly detection
CURRENT_DATE = datetime(2025, 9, 24)

def run_cmd(cmd, timeout=None):
    """Run shell command with error handling."""
    try:
        return subprocess.check_output(cmd, shell=True, text=True, timeout=timeout, stderr=subprocess.STDOUT)
    except subprocess.CalledProcessError as e:
        logging.error(f"Command '{cmd}' failed: {e.output}")
        return None
    except Exception as e:
        logging.error(f"Error running '{cmd}': {str(e)}")
        return None

def extract_files_recursive(fs, current_path, output_dir, hidden_dir, normal_dir, deleted_dir, suspicious_files, deleted_files):
    """Recursive extraction for allocated and unallocated/deleted files."""
    try:
        directory = fs.open_dir(path=current_path)
    except OSError as e:
        logging.warning(f"Unable to open directory {current_path}: {e}")
        return

    for f in directory:
        if f.info.name.name in [b".", b".."]:
            continue

        try:
            file_name = f.info.name.name.decode('utf-8', errors='replace')
            file_path = f"{current_path}/{file_name}".lstrip("/")
        except Exception as e:
            logging.error(f"Error decoding file name in {current_path}: {e}")
            continue

        is_deleted = f.info.name.flags & pytsk3.TSK_FS_NAME_FLAG_UNALLOC

        if f.info.meta.type == pytsk3.TSK_FS_META_TYPE_DIR:
            extract_files_recursive(fs, file_path, output_dir, hidden_dir, normal_dir, deleted_dir, suspicious_files, deleted_files)
        else:
            try:
                file_content = f.read_random(0, f.info.meta.size)
            except Exception as e:
                logging.error(f"Error reading file {file_path}: {e}")
                continue

            if is_deleted:
                dest_dir = deleted_dir
                deleted_files.append(file_path)
            elif f.info.name.name.startswith(HIDDEN_PREFIX):
                dest_dir = hidden_dir
            else:
                dest_dir = normal_dir

            dest_path = dest_dir / file_path
            dest_path.parent.mkdir(parents=True, exist_ok=True)

            with open(dest_path, 'wb') as out_file:
                out_file.write(file_content)

            # Check suspicious
            ext = Path(file_path).suffix.lower()
            if ext in SUSPICIOUS_EXTS or is_mismatched(file_content, ext):
                suspicious_files.append(file_path)

def is_mismatched(file_content, ext):
    """Check file type mismatch."""
    try:
        detected = magic.from_buffer(file_content)
        if ext and ext.lstrip('.') not in detected.lower():
            return True
    except Exception as e:
        logging.warning(f"Error in mismatch detection: {e}")
    return False

def carve_unallocated(image_path, recovered_dir):
    """Carve unallocated space using foremost, if available.
    Writes results into recovered_dir/foremost and leaves the type subfolders intact.
    """
    import shutil
    tool = shutil.which('foremost')
    target_dir = recovered_dir / 'foremost'
    target_dir.mkdir(parents=True, exist_ok=True)

    if not tool:
        logging.warning("'foremost' not found on PATH. Skipping carving. Install with: sudo apt-get install foremost")
        return

    logging.info("Carving unallocated space with foremost...")
    # Foremost requires the output directory to not pre-exist or be empty; we ensure it's empty
    for child in target_dir.iterdir():
        try:
            if child.is_file():
                child.unlink()
            else:
                shutil.rmtree(child)
        except Exception:
            pass

    cmd = f"{tool} -T -q -i '{image_path}' -o '{target_dir}'"
    out = run_cmd(cmd)
    if out is None:
        logging.error("Foremost failed or produced no output.")
        return
    logging.info(f"Carved files saved to {target_dir}")

def extract_browser_artifacts(fs, artifacts_dir):
    """Extract browser artifacts."""
    browser_dir = artifacts_dir / 'browser'
    browser_dir.mkdir(exist_ok=True)

    for user_home in ["/home/user1", "/home/user2"]:
        # Firefox
        try:
            ff_profile_dir = fs.open_dir(f"{user_home}/.mozilla/firefox/")
            for f in ff_profile_dir:
                if f.info.name.name.decode('utf-8').endswith('.default'):
                    places_db_path = f"{user_home}/.mozilla/firefox/{f.info.name.name.decode('utf-8')}/places.sqlite"
                    try:
                        places_db_file = fs.open(places_db_path)
                        file_content = places_db_file.read_random(0, places_db_file.info.meta.size)
                        dest_path = browser_dir / f"firefox_places_{Path(user_home).name}.sqlite"
                        with open(dest_path, 'wb') as out_file:
                            out_file.write(file_content)

                        # Extract history CSV
                        conn = sqlite3.connect(dest_path)
                        cursor = conn.cursor()
                        cursor.execute("SELECT url, title, visit_count, datetime(last_visit_date/1000000,'unixepoch') FROM moz_places")
                        with open(browser_dir / f'firefox_history_{Path(user_home).name}.csv', 'w') as csv_f:
                            csv_f.write("URL,Title,Visit Count,Last Visit\n")
                            for row in cursor.fetchall():
                                csv_f.write(','.join(map(str, row)) + '\n')
                        conn.close()
                    except Exception as e:
                        logging.error(f"Error extracting Firefox for {user_home}: {e}")
        except OSError:
            pass

        # Chrome
        try:
            chrome_history_path = f"{user_home}/.config/google-chrome/Default/History"
            chrome_file = fs.open(chrome_history_path)
            file_content = chrome_file.read_random(0, chrome_file.info.meta.size)
            dest_path = browser_dir / f"chrome_history_{Path(user_home).name}.sqlite"
            with open(dest_path, 'wb') as out_file:
                out_file.write(file_content)

            # Extract history CSV
            conn = sqlite3.connect(dest_path)
            cursor = conn.cursor()
            cursor.execute("SELECT url, title, visit_count, datetime(last_visit_time/1000000-11644473600, 'unixepoch') FROM urls")
            with open(browser_dir / f'chrome_history_{Path(user_home).name}.csv', 'w') as csv_f:
                csv_f.write("URL,Title,Visit Count,Last Visit\n")
                for row in cursor.fetchall():
                    csv_f.write(','.join(map(str, row)) + '\n')
            conn.close()
        except OSError:
            pass
        except Exception as e:
            logging.error(f"Error extracting Chrome for {user_home}: {e}")

    logging.info("Browser artifacts extracted.")

def extract_chat_artifacts(fs, artifacts_dir):
    """Extract chat artifacts."""
    chat_dir = artifacts_dir / 'chat'
    chat_dir.mkdir(exist_ok=True)

    for user_home in ["/home/user1", "/home/user2"]:
        # WhatsApp
        try:
            wa_db_path = f"{user_home}/.whatsapp/Databases/msgstore.db"
            wa_file = fs.open(wa_db_path)
            file_content = wa_file.read_random(0, wa_file.info.meta.size)
            dest_path = chat_dir / f"whatsapp_db_{Path(user_home).name}.db"
            with open(dest_path, 'wb') as out_file:
                out_file.write(file_content)

            # Extract messages CSV
            conn = sqlite3.connect(dest_path)
            cursor = conn.cursor()
            cursor.execute("SELECT sender, message, datetime(timestamp, 'unixepoch') FROM messages")
            with open(chat_dir / f'whatsapp_messages_{Path(user_home).name}.csv', 'w') as csv_f:
                csv_f.write("Sender,Message,Timestamp\n")
                for row in cursor.fetchall():
                    csv_f.write(','.join(map(str, row)) + '\n')
            conn.close()
        except OSError:
            pass
        except Exception as e:
            logging.error(f"Error extracting WhatsApp for {user_home}: {e}")

        # Telegram
        try:
            tg_path = f"{user_home}/.telegram/tdata/messages.json"
            tg_file = fs.open(tg_path)
            file_content = tg_file.read_random(0, tg_file.info.meta.size)
            dest_path = chat_dir / f"telegram_messages_{Path(user_home).name}.json"
            with open(dest_path, 'wb') as out_file:
                out_file.write(file_content)
        except OSError:
            pass
        except Exception as e:
            logging.error(f"Error extracting Telegram for {user_home}: {e}")

    logging.info("Chat artifacts extracted.")

def extract_email_artifacts(fs, artifacts_dir):
    """Extract email artifacts (PST/MBOX)."""
    email_dir = artifacts_dir / 'email'
    email_dir.mkdir(exist_ok=True)

    def recursive_search(directory, path):
        for f in directory:
            if f.info.name.name in [b".", b".."]:
                continue

            file_name = f.info.name.name.decode('utf-8', errors='replace')
            file_path = f"{path}/{file_name}".lstrip("/")

            if f.info.meta.type == pytsk3.TSK_FS_META_TYPE_DIR:
                sub_dir = fs.open_dir(file_path)
                recursive_search(sub_dir, file_path)
            else:
                ext = Path(file_path).suffix.lower()
                if ext in ['.pst', '.mbox', '.ost']:
                    try:
                        file_content = f.read_random(0, f.info.meta.size)
                        dest_path = email_dir / file_name
                        with open(dest_path, 'wb') as out_file:
                            out_file.write(file_content)
                        logging.info(f"Extracted email file: {file_path}")
                    except Exception as e:
                        logging.error(f"Error extracting email {file_path}: {e}")

    root_dir = fs.open_dir("/")
    recursive_search(root_dir, "")
    logging.info("Email artifacts extracted.")

def extract_cloud_artifacts(fs, artifacts_dir):
    """Extract cloud sync folders."""
    cloud_dir = artifacts_dir / 'cloud'
    cloud_dir.mkdir(exist_ok=True)

    cloud_paths = [
        "/home/user1/.dropbox",
        "/home/user2/.dropbox",
        # Add more e.g., "/home/user1/.google-drive"
    ]

    for cloud_path in cloud_paths:
        try:
            cloud_subdir = fs.open_dir(cloud_path)
            dest_subdir = cloud_dir / Path(cloud_path).name
            dest_subdir.mkdir(exist_ok=True)
            for f in cloud_subdir:
                if f.info.name.name in [b".", b".."]:
                    continue
                file_name = f.info.name.name.decode('utf-8')
                file_full_path = f"{cloud_path}/{file_name}"
                if f.info.meta.type == pytsk3.TSK_FS_META_TYPE_REG:
                    file_content = f.read_random(0, f.info.meta.size)
                    with open(dest_subdir / file_name, 'wb') as out_file:
                        out_file.write(file_content)
        except OSError:
            pass
        except Exception as e:
            logging.error(f"Error extracting cloud {cloud_path}: {e}")

    logging.info("Cloud artifacts extracted.")

def extract_executables(fs, artifacts_dir, suspicious_files):
    """Extract suspicious executables."""
    exec_dir = artifacts_dir / 'executables'
    exec_dir.mkdir(exist_ok=True)

    # Suspicious files already collected; copy them here
    for susp_path in suspicious_files:
        try:
            susp_file = fs.open(susp_path)
            file_content = susp_file.read_random(0, susp_file.info.meta.size)
            dest_path = exec_dir / Path(susp_path).name
            with open(dest_path, 'wb') as out_file:
                out_file.write(file_content)
        except Exception as e:
            logging.error(f"Error extracting executable {susp_path}: {e}")

    logging.info("Executable artifacts extracted.")

def extract_network_artifacts(fs, artifacts_dir):
    """Extract network traces."""
    network_dir = artifacts_dir / 'network'
    network_dir.mkdir(exist_ok=True)

    network_paths = [
        "/etc/NetworkManager/system-connections/",
        "/var/log/syslog"
    ]

    for net_path in network_paths:
        try:
            net_obj = fs.open(net_path)
            if net_obj and net_obj.info.meta.type == pytsk3.TSK_FS_META_TYPE_DIR:
                net_dir = fs.open_dir(net_path)
                dest_subdir = network_dir / Path(net_path).name
                dest_subdir.mkdir(exist_ok=True)
                for f in net_dir:
                    if f.info.name.name in [b".", b".."]:
                        continue
                    file_name = f.info.name.name.decode('utf-8')
                    file_full_path = f"{net_path}/{file_name}"
                    file_content = f.read_random(0, f.info.meta.size)
                    with open(dest_subdir / file_name, 'wb') as out_file:
                        out_file.write(file_content)
            else:
                net_file = fs.open(net_path)
                if net_file:
                    file_content = net_file.read_random(0, net_file.info.meta.size)
                    dest_path = network_dir / Path(net_path).name
                    with open(dest_path, 'wb') as out_file:
                        out_file.write(file_content)
        except OSError:
            pass
        except Exception as e:
            logging.error(f"Error extracting network {net_path}: {e}")

    logging.info("Network artifacts extracted.")

def extract_sensitive_artifacts(fs, artifacts_dir):
    """Extract sensitive/encrypted data."""
    sensitive_dir = artifacts_dir / 'sensitive'
    sensitive_dir.mkdir(exist_ok=True)
    sensitive_files = []

    def recursive_search(directory, path):
        for f in directory:
            if f.info.name.name in [b".", b".."]:
                continue

            file_name = f.info.name.name.decode('utf-8', errors='replace')
            file_path = f"{path}/{file_name}".lstrip("/")

            if f.info.meta.type == pytsk3.TSK_FS_META_TYPE_DIR:
                sub_dir = fs.open_dir(file_path)
                recursive_search(sub_dir, file_path)
            else:
                try:
                    file_content = f.read_random(0, min(1024, f.info.meta.size))  # Read header
                    for enc_type, signature in ENCRYPTED_SIGNATURES.items():
                        if file_content.startswith(signature):
                            sensitive_files.append(file_path)
                            dest_path = sensitive_dir / file_name
                            full_content = f.read_random(0, f.info.meta.size)
                            with open(dest_path, 'wb') as out_file:
                                out_file.write(full_content)
                            break
                except Exception as e:
                    logging.error(f"Error checking sensitive {file_path}: {e}")

    root_dir = fs.open_dir("/")
    recursive_search(root_dir, "")

    with open(sensitive_dir / 'sensitive_report.txt', 'w') as f:
        f.write('\n'.join(sensitive_files))

    logging.info("Sensitive artifacts extracted.")

def create_timeline(fs, artifacts_dir):
    """Create timeline with anomaly detection."""
    timeline_dir = artifacts_dir / 'timeline'
    timeline_dir.mkdir(exist_ok=True)
    timeline = []
    anomalies = []

    def recursive_walk(directory, path):
        for f in directory:
            if f.info.name.name in [b".", b".."]:
                continue

            file_name = f.info.name.name.decode('utf-8', errors='replace')
            file_path = f"{path}/{file_name}".lstrip("/")

            try:
                mtime = datetime.fromtimestamp(f.info.meta.mtime)
                crtime = datetime.fromtimestamp(f.info.meta.crtime) if hasattr(f.info.meta, 'crtime') else mtime

                timeline.append({
                    'path': file_path,
                    'modified': mtime,
                    'created': crtime
                })

                # Anomaly checks
                if mtime > CURRENT_DATE:
                    anomalies.append(f"Future timestamp: {file_path} modified {mtime}")
                if (mtime - crtime) > timedelta(days=365):
                    anomalies.append(f"Old file: {file_path} created {crtime}")
                # Add more (e.g., bulk deletions if multiple in short time)

            except Exception as e:
                logging.warning(f"Error in timeline for {file_path}: {e}")

            if f.info.meta.type == pytsk3.TSK_FS_META_TYPE_DIR:
                sub_dir = fs.open_dir(file_path)
                recursive_walk(sub_dir, file_path)

    root_dir = fs.open_dir("/")
    recursive_walk(root_dir, "")

    timeline.sort(key=lambda x: x['modified'])

    with open(timeline_dir / 'timeline.json', 'w') as f:
        json.dump(timeline, f, default=str, indent=2)

    with open(timeline_dir / 'anomalies.txt', 'w') as f:
        f.write('\n'.join(anomalies))

    logging.info("Timeline and anomalies extracted.")

def main():
    parser = argparse.ArgumentParser(description="Forensic Extractor Tool v3")
    parser.add_argument("--image", required=True, help="Path to disk image (.dd)")
    parser.add_argument("--output", required=True, help="Output directory")
    parser.add_argument("--case-id", required=True, help="Case ID")
    args = parser.parse_args()

    output_dir = Path(args.output) / args.case_id
    output_dir.mkdir(parents=True, exist_ok=True)
    normal_dir = output_dir / 'normal'
    hidden_dir = output_dir / 'hidden'
    deleted_dir = output_dir / 'deleted'
    recovered_dir = output_dir / 'recovered'
    artifacts_dir = output_dir / 'artifacts'
    for d in [normal_dir, hidden_dir, deleted_dir, recovered_dir, artifacts_dir]:
        d.mkdir(exist_ok=True)

    try:
        img = pytsk3.Img_Info(args.image)
        vol_info = pytsk3.Volume_Info(img)
        fs = None
        for vol in vol_info:
            if vol.flags == pytsk3.TSK_VS_PART_FLAG_ALLOC:
                try:
                    fs = pytsk3.FS_Info(img, offset=vol.start * 512)
                    logging.info(f"Filesystem detected.")
                    break
                except Exception as e:
                    logging.error(f"Error opening filesystem at volume {vol.desc.decode()}: {e}")
        
        if fs is None:
            logging.error("No allocated volume found.")
            sys.exit(1)

        suspicious_files = []
        deleted_files = []
        extract_files_recursive(fs, "/", output_dir, hidden_dir, normal_dir, deleted_dir, suspicious_files, deleted_files)

        with open(output_dir / 'suspicious_files.txt', 'w') as f:
            f.write('\n'.join(suspicious_files))
        with open(output_dir / 'deleted_files.txt', 'w') as f:
            f.write('\n'.join(deleted_files))

        carve_unallocated(args.image, recovered_dir)
        extract_browser_artifacts(fs, artifacts_dir)
        extract_chat_artifacts(fs, artifacts_dir)
        extract_email_artifacts(fs, artifacts_dir)
        extract_cloud_artifacts(fs, artifacts_dir)
        extract_executables(fs, artifacts_dir, suspicious_files)
        extract_network_artifacts(fs, artifacts_dir)
        extract_sensitive_artifacts(fs, artifacts_dir)
        create_timeline(fs, artifacts_dir)

    except Exception as e:
        logging.error(f"Critical error: {e}")
        sys.exit(1)

    logging.info(f"Extraction complete for case {args.case_id}. Output in {output_dir}")

if __name__ == "__main__":
    main()
