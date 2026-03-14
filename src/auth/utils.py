from datetime import datetime, timedelta, timezone
from passlib.context import CryptContext

import jwt

from src.config import config


def create_access_token(sub: str, minutes: int = 30) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": sub,
        "iat": now,
        "exp": now + timedelta(minutes=minutes),
    }
    return jwt.encode(payload, config.jwt_secret, algorithm=config.jwt_algorithm)

def create_refresh_token(sub: str, expire_days) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": sub,
        "iat": now,
        "exp": now + timedelta(days=expire_days),
        "type": "refresh",
    }
    return jwt.encode(payload, config.jwt_secret, algorithm=config.jwt_algorithm)

pwd_context = CryptContext(
    schemes=["argon2"],
    deprecated="auto"
)

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(password: str, password_hash: str) -> bool:
    return pwd_context.verify(password, password_hash)