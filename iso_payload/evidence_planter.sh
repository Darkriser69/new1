#!/bin/sh
# This script will run inside the QEMU VM to set up the forensic image.
set -ex

# --- Helper function to log actions ---
log() {
    echo "[$(date +'%Y-%m-%d %H:%M:%S')] $1" >> /mnt/evidence/setup.log
}

# --- 1. Partition and Format the Disk ---
echo "=== Partitioning /dev/sda ==="
# Create a single primary partition (sda1) using the whole disk
printf "o\nn\np\n1\n\n\nw\n" | fdisk /dev/sda
sleep 2 # Give the kernel a moment to recognize the new partition

echo "=== Formatting /dev/sda1 with ext4 ==="
mkfs.ext4 -L FORENSIC_TARGET /dev/sda1

# --- 2. Mount and Prepare ---
echo "=== Mounting Filesystem ==="
mkdir -p /mnt/evidence
mount /dev/sda1 /mnt/evidence

# --- 3. Create Users and Plant Evidence ---
echo "=== Creating Users ==="
log "Creating user 'johndoe'"
adduser -D -h /home/johndoe -s /bin/bash johndoe
mkdir -p /mnt/evidence/home/johndoe
chown -R 1000:1000 /mnt/evidence/home/johndoe

log "Creating user 'mal'"
adduser -D -h /home/mal -s /bin/bash mal
mkdir -p /mnt/evidence/home/mal
chown -R 1001:1001 /mnt/evidence/home/mal

# Move user homes to the new filesystem
mv /home/johndoe /mnt/evidence/home/
mv /home/mal /mnt/evidence/home/

# --- 4. Plant Files ---
echo "=== Planting Files ==="

# As 'johndoe', create some personal files
log "User 'johndoe' creates personal files"
touch /mnt/evidence/home/johndoe/.bash_history
cat <<EOF > /mnt/evidence/home/johndoe/my_plans.txt
My secret plans:
1. Learn to bake sourdough bread.
2. Plan a trip to the mountains.
3. Finish my novel.
EOF
chown 1000:1000 /mnt/evidence/home/johndoe/my_plans.txt
chown 1000:1000 /mnt/evidence/home/johndoe/.bash_history

# As 'mal', download a file and then delete it to test recovery
log "User 'mal' downloads a suspicious file"
wget -O /mnt/evidence/home/mal/suspicious_image.jpg https://upload.wikimedia.org/wikipedia/commons/5/5d/A_cat_and_a_dog.jpg
chown 1001:1001 /mnt/evidence/home/mal/suspicious_image.jpg
log "User 'mal' history"
echo "wget -O /mnt/evidence/home/mal/suspicious_image.jpg https://upload.wikimedia.org/wikipedia/commons/5/5d/A_cat_and_a_dog.jpg" > /mnt/evidence/home/mal/.bash_history
echo "rm /mnt/evidence/home/mal/secret_meeting.txt" >> /mnt/evidence/home/mal/.bash_history
chown 1001:1001 /mnt/evidence/home/mal/.bash_history

log "User 'mal' creates and deletes a text file"
echo "Secret meeting at midnight." > /mnt/evidence/home/mal/secret_meeting.txt
chown 1001:1001 /mnt/evidence/home/mal/secret_meeting.txt
rm /mnt/evidence/home/mal/secret_meeting.txt

# Create a PDF file with a known signature and then delete it
log "Creating and deleting a PDF file for carving test"
cat > /mnt/evidence/home/mal/deleted_report.pdf <<'EOF'
%PDF-1.4
1 0 obj << /Type /Catalog /Pages 2 0 R >> endobj
2 0 obj << /Type /Pages /Kids [3 0 R] /Count 1 >> endobj
3 0 obj << /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R >> endobj
4 0 obj << /Length 52 >> stream
BT /F1 24 Tf 100 700 Td (This is a deleted PDF!) Tj ET
endstream
endobj
trailer << /Size 5 /Root 1 0 R >>
EOF
chown 1001:1001 /mnt/evidence/home/mal/deleted_report.pdf
rm /mnt/evidence/home/mal/deleted_report.pdf

log "Evidence planting script finished"

# --- 5. Unmount and Shutdown ---
echo "=== Finalizing Image ==="
sync
umount /mnt/evidence
echo "=== Setup Complete. Powering off. ==="
poweroff -f
