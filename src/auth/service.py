import hashlib
from datetime import datetime, timedelta, timezone
from uuid import UUID

import httpx
import jwt
from fastapi import HTTPException
from fastapi import Response
from jwt import PyJWKClient
from sqlalchemy import select, func
from sqlalchemy.exc import IntegrityError

from src.auth.constants import REFRESH_TOKEN_EXPIRE_DAYS
from src.auth.models import RefreshToken
from src.auth.utils import create_refresh_token, create_access_token, verify_password, hash_password
from src.config import config
from src.database import SessionLocal
from src.models import User

GOOGLE_JWKS_URL = "https://www.googleapis.com/oauth2/v3/certs"
GOOGLE_ISSUERS = ["https://accounts.google.com", "accounts.google.com"]

async def save_refresh_token(token: str, user_id: UUID, expire_days):
    now = datetime.now(timezone.utc)
    refresh_token_hash = hashlib.sha256(token.encode("utf-8")).hexdigest()

    async with SessionLocal() as session:
        session.add(
            RefreshToken(
                user_id=user_id,
                token_hash=refresh_token_hash,
                issued_at=int(now.timestamp()),
                expires_at=int((now + timedelta(days=expire_days)).timestamp()),
                revoked_at=None,
            )
        )
        await session.commit()


async def save_and_get_tokens(user_id: UUID, response: Response):
    refresh_token = create_refresh_token(str(user_id), expire_days=REFRESH_TOKEN_EXPIRE_DAYS)
    await save_refresh_token(refresh_token, user_id, expire_days=REFRESH_TOKEN_EXPIRE_DAYS)

    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        secure=False,
        samesite="lax",
        max_age=REFRESH_TOKEN_EXPIRE_DAYS * 24 * 3600,
        path="/auth",
    )

    return {
        "access_token": create_access_token(str(user_id)),
    }


def validate_token(token: str, *, token_type: str = "access") -> dict:
    try:
        payload = jwt.decode(
            token,
            config.jwt_secret,
            algorithms=[config.jwt_algorithm],
            options={"require": ["exp", "iat", "sub"]},
        )

        if token_type == "access" and payload.get("type") == "refresh":
            raise HTTPException(status_code=401, detail="Refresh token used as access token")

        if token_type == "refresh" and payload.get("type") != "refresh":
            raise HTTPException(status_code=401, detail="Invalid refresh token")

        return payload
    except jwt.ExpiredSignatureError:
        if token_type == "refresh":
            raise HTTPException(status_code=401, detail="Refresh token expired")
        raise HTTPException(status_code=401, detail="Access token expired")
    except jwt.InvalidTokenError:
        if token_type == "refresh":
            raise HTTPException(status_code=401, detail="Invalid refresh token")
        raise HTTPException(status_code=401, detail="Invalid access token")

async def get_or_create_provider_user(claims):
    provider_user_id = claims.get("sub")

    if not provider_user_id:
        raise HTTPException(status_code=400, detail="Provider user id not found")

    async with SessionLocal() as session:
        result = await session.execute(
            select(User).where(
                User.provider == "google",
                User.provider_user_id == provider_user_id,
            )
        )

        user = result.scalar_one_or_none()

        if user is None:
            user = User(
                first_name=claims.get("given_name", ""),
                last_name=claims.get("family_name", ""),
                email=claims.get("email", ""),
                provider="google",
                provider_user_id=provider_user_id,
            )
            session.add(user)

            try:
                await session.commit()

                return user
            except IntegrityError:
                await session.rollback()
                raise HTTPException(status_code=409, detail="User already exists")

        return user

async def get_google_tokens(code: str):
    async with httpx.AsyncClient(timeout=10) as client:
        resp = await client.post(
            "https://oauth2.googleapis.com/token",
            data={
                "code": code,
                "client_id": config.google_client_id,
                "client_secret": config.google_client_secret,
                "redirect_uri": config.google_redirect_uri,
                "grant_type": "authorization_code",
            },
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )

        if resp.status_code != 200:
            raise HTTPException(status_code=400, detail=resp.text)

        return resp.json()

def validate_google_id_token(id_token: str) -> dict:
    try:
        jwks_client = PyJWKClient(GOOGLE_JWKS_URL)
        signing_key = jwks_client.get_signing_key_from_jwt(id_token)

        payload = jwt.decode(
            id_token,
            signing_key.key,
            algorithms=["RS256"],
            audience=config.google_client_id,
            issuer=GOOGLE_ISSUERS
        )

        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="ID token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid ID token")


async def exchange_code_for_tokens(code: str, response: Response):
    tokens = await get_google_tokens(code)

    id_token = tokens.get("id_token")
    if not id_token:
        raise HTTPException(status_code=400, detail="id_token not found")

    claims = validate_google_id_token(id_token)
    user = await get_or_create_provider_user(claims)

    return await save_and_get_tokens(user.id, response)


async def login_user(email: str, password: str, response: Response):
    async with SessionLocal() as session:
        result = await session.execute(
            select(User).where(
                func.lower(User.email) == email.lower(),
                User.provider == "local"
            )
        )

        user = result.scalar_one_or_none()

        if user is None:
            raise HTTPException(status_code=401, detail="Invalid credentials")

        if user.password_hash is None or not verify_password(password, user.password_hash):
            raise HTTPException(status_code=401, detail="Invalid credentials")

        return await save_and_get_tokens(user.id, response)


async def register_user(email: str, password: str, response: Response):
    async with SessionLocal() as session:
        result = await session.execute(
            select(User).where(
                func.lower(User.email) == email.lower(),
                User.provider == "local"
            )
        )

        user = result.scalar_one_or_none()

        if user is not None:
            raise HTTPException(status_code=409, detail="User already exists")

        user = User(
            email=email,
            password_hash=hash_password(password)
        )

        session.add(user)

        try:
            await session.commit()
        except IntegrityError:
            await session.rollback()
            raise HTTPException(status_code=409, detail="User already exists")

        return await save_and_get_tokens(user.id, response)


async def refresh_tokens(refresh_token: str, response: Response):
    if refresh_token is None:
        raise HTTPException(status_code=401, detail="Invalid refresh token")

    async with SessionLocal() as session:
        validate_token(refresh_token, token_type="refresh")
        refresh_token_hash = hashlib.sha256(refresh_token.encode("utf-8")).hexdigest()

        result = await session.execute(
            select(RefreshToken).where(
                RefreshToken.token_hash == refresh_token_hash
            )
        )

        db_refresh_token = result.scalar_one_or_none()

        if db_refresh_token is None:
            raise HTTPException(status_code=401, detail="Invalid refresh token")

        now_ts = int(datetime.now(timezone.utc).timestamp())

        if db_refresh_token.revoked_at is not None:
            raise HTTPException(status_code=401, detail="Refresh token revoked")

        if db_refresh_token.expires_at <= now_ts:
            raise HTTPException(status_code=401, detail="Refresh token expired")

        db_refresh_token.revoked_at = now_ts

        await session.commit()

        return await save_and_get_tokens(db_refresh_token.user_id, response=response)


async def logout_user(refresh_token: str, response: Response):
    if refresh_token is None:
        raise HTTPException(status_code=401, detail="Invalid refresh token")

    async with SessionLocal() as session:
        refresh_token_hash = hashlib.sha256(refresh_token.encode("utf-8")).hexdigest()

        result = await session.execute(
            select(RefreshToken).where(
                RefreshToken.token_hash == refresh_token_hash,
                RefreshToken.revoked_at.is_(None)
            )
        )

        db_refresh_token = result.scalar_one_or_none()

        if db_refresh_token is not None:
            db_refresh_token.revoked_at = int(datetime.now(timezone.utc).timestamp())

        response.delete_cookie(key="refresh_token", path="/auth")

        await session.commit()