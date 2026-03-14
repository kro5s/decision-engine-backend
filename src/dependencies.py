from fastapi import Header, HTTPException
from sqlalchemy import select

from src.auth.service import validate_token
from src.database import SessionLocal
from src.models import User


async def get_current_user(authorization: str = Header(None)):
    if authorization is None:
        raise HTTPException(status_code=401, detail="Missing access token")

    token = authorization.removeprefix("Bearer ").strip()
    payload = validate_token(token, token_type="access")
    user_id = payload["sub"]

    async with SessionLocal() as session:
        result = await session.execute(
            select(User).where(User.id == user_id)
        )

        user = result.scalar_one_or_none()

        if not user:
            raise HTTPException(status_code=401, detail="Invalid token")

        return user