"""
Gym Management System - Configuration
"""
import os
import sys

# Application paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, 'data')
DB_PATH = os.path.join(DATA_DIR, 'gym.db')
BACKUP_DIR = os.path.join(DATA_DIR, 'backups')
PHOTOS_DIR = os.path.join(DATA_DIR, 'member_photos')

# Create directories if they don't exist
for path in [DATA_DIR, BACKUP_DIR, PHOTOS_DIR]:
    os.makedirs(path, exist_ok=True)

# Application settings
APP_NAME = "RAK FitManage"
APP_VERSION = "1.0.0"
COMPANY_NAME = "RAK FitManage"

# Encryption key file (for sensitive data - generated on first run)
ENCRYPTION_KEY_FILE = os.path.join(DATA_DIR, '.key')

# Backup settings
AUTO_BACKUP_ENABLED = True
AUTO_BACKUP_INTERVAL_DAYS = 7
MAX_BACKUP_FILES = 10

# Member ID format
MEMBER_ID_PREFIX = "MEM"
MEMBER_ID_PADDING = 6

# Receipt number format
RECEIPT_PREFIX = "RCP"
RECEIPT_PADDING = 8
