#!/bin/bash
# Create a compact EXT4 disk image that contains a file which is deleted,
# so the extractor can show it under deleted and recovered (via foremost).
# Requires: sudo, losetup, parted, mkfs.ext4, sha256sum
set -euo pipefail

IMG_NAME="test_deleted_recovered.dd"
IMG_SIZE_MB=${IMG_SIZE_MB:-128}
MNT="/mnt/test_deleted_recovered"

cleanup() {
  local loop_dev="$1"
  echo "[*] Cleanup..."
  sync || true
  for i in {1..3}; do sudo umount "$MNT" 2>/dev/null && break || sleep 1; done || true
  sudo rmdir "$MNT" 2>/dev/null || true
  if [[ -n "$loop_dev" ]]; then sudo losetup -d "$loop_dev" 2>/dev/null || true; fi
}

main() {
  pushd "$(dirname "$0")" >/dev/null

  echo "[*] Creating ${IMG_SIZE_MB}MB image: $IMG_NAME"
  sudo dd if=/dev/zero of="$IMG_NAME" bs=1M count=$IMG_SIZE_MB status=progress
  sudo chmod 644 "$IMG_NAME"

  echo "[*] Partitioning..."
  sudo losetup -D
  LOOP_DEV=$(sudo losetup -fP --show "$IMG_NAME")
  sudo parted -s "$LOOP_DEV" mklabel msdos
  sudo parted -s -a optimal "$LOOP_DEV" mkpart primary ext4 0% 100%
  sudo losetup -d "$LOOP_DEV"

  echo "[*] Formatting ext4..."
  LOOP_DEV=$(sudo losetup -fP --show "$IMG_NAME")
  PART_DEV="${LOOP_DEV}p1"
  sudo mkfs.ext4 -L "TestDisk" "$PART_DEV"

  echo "[*] Mounting..."
  sudo mkdir -p "$MNT"
  sudo mount "$PART_DEV" "$MNT"

  echo "[*] Creating file structure and content..."
  sudo mkdir -p "$MNT/home/user/Docs" "$MNT/tmp" "$MNT/etc"

  # Normal files
  echo "Normal log" | sudo tee "$MNT/varlog.txt" >/dev/null
  echo "Hello world" | sudo tee "$MNT/home/user/Docs/readme.txt" >/dev/null

  # Create larger, signature-rich files (JPEG, PDF, PNG, ZIP) then delete them
  echo "[*] Generating signature-rich files (JPEG/PDF/PNG/ZIP)..."
  python3 - <<'PY'
from pathlib import Path

def write_jpeg(p: Path, size=256*1024):
    soi = bytes.fromhex('FFD8')
    jfif = bytes.fromhex('FFE000104A46494600010101004800480000')
    body = b'J' * (size - len(soi) - len(jfif) - 2)
    eoi = bytes.fromhex('FFD9')
    p.write_bytes(soi + jfif + body + eoi)

def write_pdf(p: Path, size=128*1024):
    header = b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n"
    body = b"BT /F1 12 Tf 72 720 Td (Recovered Test PDF) Tj ET\n" + b'A' * (size - len(header) - 6)
    eof = b"\n%%EOF\n"
    p.write_bytes(header + body + eof)

def write_png(p: Path, size=100*1024):
    sig = bytes.fromhex('89504E470D0A1A0A')
    # Minimal IHDR (13 bytes data)
    import struct, zlib
    ihdr_data = struct.pack('>IIBBBBB', 64, 64, 8, 2, 0, 0, 0)
    ihdr = (b"\x00\x00\x00\x0dIHDR" + ihdr_data + struct.pack('>I', zlib.crc32(b'IHDR'+ihdr_data) & 0xffffffff))
    # IDAT with filler
    filler = b'\x00' * max(1, size - len(sig) - len(ihdr) - 12)
    idat_data = zlib.compress(filler)
    idat = (len(idat_data).to_bytes(4,'big') + b'IDAT' + idat_data + struct.pack('>I', zlib.crc32(b'IDAT'+idat_data) & 0xffffffff))
    iend = b"\x00\x00\x00\x00IEND\xaeB`\x82"
    p.write_bytes(sig + ihdr + idat + iend)

def write_zip(p: Path, size=64*1024):
    # Minimal ZIP with one file (signature PK\x03\x04 ... PK\x01\x02 ... PK\x05\x06)
    import struct, time
    fname = b'test.txt'
    data = b'Recovered ZIP payload' + b'Z' * (size - 200)
    dos_time = (time.localtime().tm_hour << 11) | (time.localtime().tm_min << 5) | (time.localtime().tm_sec // 2)
    dos_date = ((time.localtime().tm_year-1980) << 9) | ((time.localtime().tm_mon) << 5) | time.localtime().tm_mday
    # Local file header
    lf = b'PK\x03\x04' + struct.pack('<HHHHHIIIHH', 20, 0, 0, dos_time, dos_date, 0, len(data), len(data), len(fname), 0) + fname + data
    # Central directory header
    cd = b'PK\x01\x02' + struct.pack('<HHHHHHIIIHHHHHII', 20, 20, 0, 0, dos_time, dos_date, 0, len(data), len(data), len(fname), 0, 0, 0, 0, 0, 0) + fname
    # End of central directory
    eocd = b'PK\x05\x06' + struct.pack('<HHHHIIH', 0, 0, 1, 1, len(cd), len(lf), 0)
    p.write_bytes(lf + cd + eocd)

Path('/tmp/secret_photo.jpg').unlink(missing_ok=True)
Path('/tmp/deleted_manual.pdf').unlink(missing_ok=True)
Path('/tmp/hidden_image.png').unlink(missing_ok=True)
Path('/tmp/arch.zip').unlink(missing_ok=True)

write_jpeg(Path('/tmp/secret_photo.jpg'))
write_pdf(Path('/tmp/deleted_manual.pdf'))
write_png(Path('/tmp/hidden_image.png'))
write_zip(Path('/tmp/arch.zip'))
PY
  sudo cp /tmp/secret_photo.jpg "$MNT/tmp/secret_photo.jpg"
  sudo cp /tmp/deleted_manual.pdf "$MNT/tmp/deleted_manual.pdf"
  sudo cp /tmp/hidden_image.png "$MNT/tmp/hidden_image.png"
  sudo cp /tmp/arch.zip "$MNT/tmp/arch.zip"

  echo "[*] Deleting the test files to mark as deleted on FS..."
  sudo rm -f "$MNT/tmp/secret_photo.jpg"
  sudo rm -f "$MNT/tmp/deleted_manual.pdf"
  sudo rm -f "$MNT/tmp/hidden_image.png"
  sudo rm -f "$MNT/tmp/arch.zip"

  echo "[*] Unmounting and cleaning up..."
  cleanup "$LOOP_DEV"

  echo "[*] Computing SHA-256..."
  sha256sum "$IMG_NAME" | tee "${IMG_NAME}.sha256"

  echo "[+] Image ready: $(pwd)/$IMG_NAME"
  echo "    Contains deleted JPEG and PDF content for recovery tests."
  popd >/dev/null
}

main "$@"
