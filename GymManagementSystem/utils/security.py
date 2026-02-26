"""
Gym Management System - Security Utilities
"""
import hashlib
import secrets
import os
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import base64

# Add parent to path
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import ENCRYPTION_KEY_FILE, DATA_DIR


def hash_password(password: str) -> str:
    """Hash password using SHA-256 with salt."""
    salt = b'gym_mgmt_salt_2024'  # Static salt for offline use
    key = hashlib.pbkdf2_hmac('sha256', password.encode(), salt, 100000)
    return base64.b64encode(key).decode()


def verify_password(password: str, password_hash: str) -> bool:
    """Verify password against hash."""
    return hash_password(password) == password_hash


def get_encryption_key():
    """Get or create encryption key for sensitive data."""
    os.makedirs(DATA_DIR, exist_ok=True)
    if os.path.exists(ENCRYPTION_KEY_FILE):
        with open(ENCRYPTION_KEY_FILE, 'rb') as f:
            return f.read()
    
    key = Fernet.generate_key()
    with open(ENCRYPTION_KEY_FILE, 'wb') as f:
        f.write(key)
    return key


def encrypt_data(data: str) -> bytes:
    """Encrypt sensitive string data."""
    key = get_encryption_key()
    f = Fernet(key)
    return f.encrypt(data.encode())


def decrypt_data(encrypted: bytes) -> str:
    """Decrypt sensitive data."""
    key = get_encryption_key()
    f = Fernet(key)
    return f.decrypt(encrypted).decode()


def generate_receipt_number() -> str:
    """Generate unique receipt number."""
    import sqlite3
    from config import DB_PATH, RECEIPT_PREFIX, RECEIPT_PADDING
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.execute(
        "SELECT receipt_number FROM payments ORDER BY id DESC LIMIT 1"
    )
    row = cursor.fetchone()
    conn.close()
    
    if row and row[0]:
        try:
            num = int(row[0].replace(RECEIPT_PREFIX, ""))
            next_num = num + 1
        except ValueError:
            next_num = 1
    else:
        next_num = 1
    
    return f"{RECEIPT_PREFIX}{str(next_num).zfill(RECEIPT_PADDING)}"
