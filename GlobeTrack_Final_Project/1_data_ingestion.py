import boto3
import hashlib
import datetime
import os
import csv

# --- CONFIGURATION ---
s3_client = boto3.client('s3')
BUCKET_NAME = 'globetrack-logistics-project-01'
RAW_ZONE_PREFIX = 'raw_data/'
MANIFEST_FILE = 'ingestion_manifest.csv'

def generate_checksum(file_path):
    """Creates a digital fingerprint to ensure the file isn't corrupted."""
    md5_hash = hashlib.md5()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            md5_hash.update(chunk)
    return md5_hash.hexdigest()

def update_manifest(file_name, checksum, status):
    """Logs the file details into our tracking logbook."""
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    file_exists = os.path.isfile(MANIFEST_FILE)
    
    with open(MANIFEST_FILE, mode='a', newline='') as file:
        writer = csv.writer(file)
        if not file_exists:
            writer.writerow(['Timestamp', 'File_Name', 'Checksum', 'Status'])
        writer.writerow([timestamp, file_name, checksum, status])

def upload_to_s3(local_file_path):
    """Automatically uploads the file and checks for errors."""
    file_name = os.path.basename(local_file_path)
    
    # Quarantine Check: Is the file completely empty?
    if os.path.getsize(local_file_path) == 0:
        update_manifest(file_name, "NULL", "FAILED_QUARANTINED")
        return

    checksum = generate_checksum(local_file_path)
    s3_key = f"{RAW_ZONE_PREFIX}{file_name}"
    
    try:
        s3_client.upload_file(local_file_path, BUCKET_NAME, s3_key)
        update_manifest(file_name, checksum, "SUCCESS_LANDED")
    except Exception as e:
        update_manifest(file_name, checksum, f"FAILED_ERROR: {str(e)}")

if __name__ == "__main__":
    # Simulating a file upload for the demonstration
    sample_file = 'raw_truck_data.csv'
    with open(sample_file, 'w') as f:
        f.write("sensor_id,timestamp,temperature,humidity,cargo_area\n")
        f.write("fc29fb5d,08-02-2026 11:51,2.5,65,cargo_hold\n")
        
    upload_to_s3(sample_file)