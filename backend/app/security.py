import hashlib
import hmac
import secrets

from fastapi import Request

from app.config import get_settings
from app.errors import ApiException


def hash_password(password: str) -> str:
    """Hash a password using scrypt with a random 16-byte salt."""
    salt = secrets.token_bytes(16)
    digest = hashlib.scrypt(password.encode("utf-8"), salt=salt, n=16384, r=8, p=1)
    return f"scrypt${salt.hex()}${digest.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    """Verify a password against a stored scrypt hash in constant time."""
    try:
        algo, salt_hex, digest_hex = stored_hash.split("$", 2)
        if algo != "scrypt":
            return False
        salt = bytes.fromhex(salt_hex)
        expected = bytes.fromhex(digest_hex)
    except ValueError:
        return False
    candidate = hashlib.scrypt(password.encode("utf-8"), salt=salt, n=16384, r=8, p=1)
    return hmac.compare_digest(candidate, expected)


def new_session_id() -> str:
    return secrets.token_urlsafe(32)


def new_csrf_token() -> str:
    return secrets.token_urlsafe(32)


def verify_origin(request: Request) -> None:
    """Reject cross-origin anonymous auth POSTs when Origin header is present."""
    origin = request.headers.get("origin")
    if not origin:
        return
    settings = get_settings()
    if origin not in settings.allowed_origins:
        raise ApiException(
            status_code=403,
            code="origin_denied",
            message="Request origin is not allowed.",
        )
