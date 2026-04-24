import jwt
import bcrypt
import base64
from datetime import datetime, timedelta, timezone
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import padding
import os

from app.core.config import get_settings

settings = get_settings()


# ─────────────────────────────────────────────
# JWT
# ─────────────────────────────────────────────

def create_access_token(payload: dict) -> str:
    data = payload.copy()
    # Sin expiración - token válido indefinidamente
    return jwt.encode(
        data,
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM,
    )


def decode_access_token(token: str) -> dict:
    return jwt.decode(
        token,
        settings.JWT_SECRET_KEY,
        algorithms=[settings.JWT_ALGORITHM],
    )


# ─────────────────────────────────────────────
# bcrypt  (salt rounds >= 12 — documento maestro)
# ─────────────────────────────────────────────

def hash_password(plain: str) -> str:
    salt = bcrypt.gensalt(rounds=12)
    return bcrypt.hashpw(plain.encode(), salt).decode()


def verify_password(plain: str, hashed: str) -> bool:
    return bcrypt.checkpw(plain.encode(), hashed.encode())


# ─────────────────────────────────────────────
# AES-256  (tokens de aplicación S2S)
# ─────────────────────────────────────────────

def _get_aes_key() -> bytes:
    raw = settings.AES_SECRET_KEY.encode()
    # Rellena o trunca a exactamente 32 bytes
    return raw[:32].ljust(32, b"\0")


def encrypt_app_token(plain_token: str) -> str:
    key = _get_aes_key()
    iv = os.urandom(16)
    padder = padding.PKCS7(128).padder()
    padded = padder.update(plain_token.encode()) + padder.finalize()
    cipher = Cipher(
        algorithms.AES(key), modes.CBC(iv), backend=default_backend()
    )
    encryptor = cipher.encryptor()
    ct = encryptor.update(padded) + encryptor.finalize()
    return base64.b64encode(iv + ct).decode()


def decrypt_app_token(encrypted_token: str) -> str:
    key = _get_aes_key()
    raw = base64.b64decode(encrypted_token.encode())
    iv, ct = raw[:16], raw[16:]
    cipher = Cipher(
        algorithms.AES(key), modes.CBC(iv), backend=default_backend()
    )
    decryptor = cipher.decryptor()
    padded = decryptor.update(ct) + decryptor.finalize()
    unpadder = padding.PKCS7(128).unpadder()
    return (unpadder.update(padded) + unpadder.finalize()).decode()


def verify_app_token(encrypted_token: str, expected_plain: str) -> bool:
    try:
        return decrypt_app_token(encrypted_token) == expected_plain
    except Exception:
        return False