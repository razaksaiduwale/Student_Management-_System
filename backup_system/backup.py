import subprocess
from datetime import datetime
from pathlib import Path
import zipfile
from cryptography.fernet import Fernet
import boto3


# ================================================
# CONFIGURATION
# ================================================

# MySQL configuration
MYSQL_USER = "root"
MYSQL_DATABASE = "student_management"

# MySQL dump executable
MYSQLDUMP_PATH = r"C:\Program Files\MySQL\MySQL Server 8.0\bin\mysqldump.exe"

# Backup folder
BACKUP_DIR = Path(r"D:\CloudBackup")
BACKUP_DIR.mkdir(parents=True, exist_ok=True)

# Encryption key
KEY_FILE = Path(__file__).parent / "encryption.key"

# AWS S3 configuration
S3_BUCKET = "razak-secure-cloud-backup"
S3_FOLDER = "database-backups/"


# ================================================
# TIMESTAMP & FILE NAMES
# ================================================

timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

sql_file = BACKUP_DIR / f"student_backup_{timestamp}.sql"
zip_file = BACKUP_DIR / f"student_backup_{timestamp}.zip"
encrypted_file = BACKUP_DIR / f"student_backup_{timestamp}.enc"


print("Starting database backup...")


try:

    # ============================================
    # STEP 1: MYSQL DATABASE BACKUP
    # ============================================

    command = [
        MYSQLDUMP_PATH,
        "-u", MYSQL_USER,
        "-p",
        MYSQL_DATABASE
    ]

    with open(sql_file, "w", encoding="utf-8") as file:
        subprocess.run(
            command,
            stdout=file,
            check=True
        )

    print("Database backup completed successfully!")
    print(f"SQL file: {sql_file}")


    # ============================================
    # STEP 2: ZIP COMPRESSION
    # ============================================

    print("Compressing backup...")

    with zipfile.ZipFile(
        zip_file,
        "w",
        zipfile.ZIP_DEFLATED
    ) as zipf:

        zipf.write(
            sql_file,
            arcname=sql_file.name
        )

    print("ZIP compression completed successfully!")
    print(f"ZIP file: {zip_file}")

    # Delete original SQL file
    sql_file.unlink()


    # ============================================
    # STEP 3: ENCRYPTION
    # ============================================

    print("Encrypting backup...")

    # Load encryption key
    with open(KEY_FILE, "rb") as key_file:
        key = key_file.read()

    cipher = Fernet(key)

    # Read ZIP file
    with open(zip_file, "rb") as file:
        zip_data = file.read()

    # Encrypt ZIP
    encrypted_data = cipher.encrypt(zip_data)

    # Save encrypted backup
    with open(encrypted_file, "wb") as file:
        file.write(encrypted_data)

    print("Encryption completed successfully!")
    print(f"Encrypted backup: {encrypted_file}")

    # Delete unencrypted ZIP
    zip_file.unlink()

    print("Original ZIP file deleted.")


    # ============================================
    # STEP 4: UPLOAD TO AWS S3
    # ============================================

    print("Uploading backup to Amazon S3...")

    s3 = boto3.client("s3")

    s3_key = f"{S3_FOLDER}{encrypted_file.name}"

    s3.upload_file(
        str(encrypted_file),
        S3_BUCKET,
        s3_key
    )

    print("Backup uploaded successfully to Amazon S3!")
    print(f"S3 location: s3://{S3_BUCKET}/{s3_key}")

    print()
    print("========================================")
    print("BACKUP PROCESS COMPLETED SUCCESSFULLY!")
    print("========================================")


except subprocess.CalledProcessError:
    print("Database backup failed!")


except FileNotFoundError as e:
    print(f"File not found: {e}")


except Exception as e:
    print(f"Error: {e}")

##& 'd:\Django\Student_Management_Sys\env\Scripts\python.exe' ...
#dir D:\CloudBackup