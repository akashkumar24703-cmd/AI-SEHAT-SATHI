import base64
import hashlib
import json
from cryptography.fernet import Fernet, InvalidToken
from app.config import DATA_ENCRYPTION_KEY, SECRET_KEY


def _fernet() -> Fernet:
    key = DATA_ENCRYPTION_KEY.strip()
    if not key:
        digest = hashlib.sha256((SECRET_KEY + ":sehatsaathi-data-v1").encode()).digest()
        key = base64.urlsafe_b64encode(digest).decode()
    try:
        return Fernet(key.encode())
    except Exception as exc:
        raise RuntimeError("DATA_ENCRYPTION_KEY must be a valid Fernet key") from exc


def encrypt_text(value: str) -> str:
    return _fernet().encrypt(value.encode("utf-8")).decode("ascii")


def decrypt_text(value: str) -> str:
    try:
        return _fernet().decrypt(value.encode("ascii")).decode("utf-8")
    except InvalidToken as exc:
        raise ValueError("Could not decrypt stored health data. Check DATA_ENCRYPTION_KEY.") from exc


def encrypt_json(value: dict) -> str:
    return encrypt_text(json.dumps(value, ensure_ascii=False))


def decrypt_json(value: str) -> dict:
    return json.loads(decrypt_text(value))


def encrypt_bytes(value: bytes) -> bytes:
    return _fernet().encrypt(value)


def decrypt_bytes(value: bytes) -> bytes:
    return _fernet().decrypt(value)
