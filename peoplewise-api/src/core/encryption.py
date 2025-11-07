"""
Encryption utilities for sensitive data like SSN.
Uses Fernet encryption for secure, reversible encryption.
"""
from cryptography.fernet import Fernet
import base64
import os
from typing import Optional

from src.core.config import settings


def get_encryption_key() -> bytes:
    """
    Get or generate encryption key for sensitive data.
    In production, this should come from a secure key management service.
    """
    # Use environment variable or generate a key
    key = os.environ.get("ENCRYPTION_KEY")
    if not key:
        # Generate a key if none exists (for development only)
        key = Fernet.generate_key().decode()
        print(f"Generated encryption key: {key}")
        print("IMPORTANT: Set ENCRYPTION_KEY environment variable in production!")
    
    return key.encode() if isinstance(key, str) else key


def encrypt_ssn(ssn: str) -> Optional[str]:
    """
    Encrypt SSN for secure storage.
    Returns base64-encoded encrypted string.
    """
    if not ssn:
        return None
        
    try:
        key = get_encryption_key()
        f = Fernet(key)
        encrypted = f.encrypt(ssn.encode())
        return base64.b64encode(encrypted).decode()
    except Exception as e:
        print(f"Failed to encrypt SSN: {e}")
        return None


def decrypt_ssn(encrypted_ssn: str) -> Optional[str]:
    """
    Decrypt SSN for authorized access.
    Returns decrypted SSN string.
    """
    if not encrypted_ssn:
        return None
        
    try:
        key = get_encryption_key()
        f = Fernet(key)
        encrypted_bytes = base64.b64decode(encrypted_ssn.encode())
        decrypted = f.decrypt(encrypted_bytes)
        return decrypted.decode()
    except Exception as e:
        print(f"Failed to decrypt SSN: {e}")
        return None


def mask_ssn(ssn: Optional[str]) -> Optional[str]:
    """
    Mask SSN for display purposes.
    Shows only last 4 digits: XXX-XX-1234
    """
    if not ssn:
        return None
        
    if len(ssn) >= 4:
        return f"XXX-XX-{ssn[-4:]}"
    return "XXX-XX-XXXX"


def validate_ssn(ssn: str) -> bool:
    """
    Basic SSN format validation.
    Accepts formats: 123456789, 123-45-6789
    """
    if not ssn:
        return False
        
    # Remove dashes and spaces
    clean_ssn = ssn.replace("-", "").replace(" ", "")
    
    # Must be exactly 9 digits
    if len(clean_ssn) != 9 or not clean_ssn.isdigit():
        return False
        
    # Basic validation rules (not exhaustive)
    # SSN cannot start with 000, 666, or 9XX
    area = clean_ssn[:3]
    if area in ["000", "666"] or area.startswith("9"):
        return False
        
    return True