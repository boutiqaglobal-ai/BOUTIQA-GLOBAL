"""
BOUTIQA GLOBAL - Security Core
Dependency-free security primitives for the development baseline.
Production still requires a reviewed identity provider, persistent rate limiting,
managed secrets/KMS, TLS, WAF, monitoring and independent security testing.
"""
from __future__ import annotations
import hashlib
import hmac
import os
import secrets
import time
from typing import Optional

_SCRYPT_N = 2**14
_SCRYPT_R = 8
_SCRYPT_P = 1
_SALT_BYTES = 16
_KEY_BYTES = 32
_MAX_PASSWORD_BYTES = 1024
_WEBHOOK_MAX_AGE_SECONDS = 300


def generate_secret_token(nbytes: int = 32) -> str:
    if nbytes < 32:
        raise ValueError("Security tokens must contain at least 256 bits.")
    return secrets.token_urlsafe(nbytes)


def hash_password(password: str) -> str:
    if not isinstance(password, str) or len(password) < 12:
        raise ValueError("Password must be at least 12 characters.")
    raw = password.encode("utf-8")
    if len(raw) > _MAX_PASSWORD_BYTES:
        raise ValueError("Password is too long.")
    salt = secrets.token_bytes(_SALT_BYTES)
    digest = hashlib.scrypt(raw, salt=salt, n=_SCRYPT_N, r=_SCRYPT_R,
                            p=_SCRYPT_P, dklen=_KEY_BYTES)
    return "scrypt$" + str(_SCRYPT_N) + "$" + salt.hex() + "$" + digest.hex() + "$1"


def verify_password(password: str, encoded_hash: str) -> bool:
    try:
        algorithm, n_text, salt_hex, digest_hex, _marker = encoded_hash.split("$")
        if algorithm != "scrypt":
            return False
        n = int(n_text)
        salt = bytes.fromhex(salt_hex)
        expected = bytes.fromhex(digest_hex)
        if n < 2**14 or n > 2**18 or len(salt) != _SALT_BYTES:
            return False
        if len(expected) != _KEY_BYTES or len(password.encode("utf-8")) > _MAX_PASSWORD_BYTES:
            return False
        actual = hashlib.scrypt(password.encode("utf-8"), salt=salt, n=n,
                                r=_SCRYPT_R, p=_SCRYPT_P, dklen=len(expected))
        return hmac.compare_digest(actual, expected)
    except (AttributeError, TypeError, ValueError, MemoryError):
        return False


def verify_hmac_webhook(secret: str, timestamp: str, body: bytes,
                        supplied_signature: str, *, now: Optional[int] = None,
                        max_age_seconds: int = _WEBHOOK_MAX_AGE_SECONDS) -> bool:
    """Signature: sha256=<hex HMAC-SHA256(timestamp + '.' + raw_body)>."""
    if not secret or not timestamp or not supplied_signature:
        return False
    try:
        ts = int(timestamp)
    except (TypeError, ValueError):
        return False
    current = int(time.time()) if now is None else int(now)
    if max_age_seconds <= 0 or abs(current - ts) > max_age_seconds:
        return False
    expected = "sha256=" + hmac.new(
        secret.encode("utf-8"), timestamp.encode("ascii") + b"." + body,
        hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, supplied_signature)


def create_hmac_webhook_signature(secret: str, timestamp: str, body: bytes) -> str:
    if not secret or not timestamp:
        raise ValueError("Secret and timestamp are required.")
    return "sha256=" + hmac.new(
        secret.encode("utf-8"), timestamp.encode("ascii") + b"." + body,
        hashlib.sha256).hexdigest()


def require_secret_from_env(name: str, *, minimum_length: int = 32) -> str:
    value = os.environ.get(name, "")
    if len(value) < minimum_length:
        raise RuntimeError("Missing or weak secret: configure " + name)
    return value
