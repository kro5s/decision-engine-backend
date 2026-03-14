from fastapi import APIRouter, Response, Cookie, HTTPException
from fastapi.params import Depends

from src.auth.schemas import LoginRequest, RegisterRequest
from src.auth.service import exchange_code_for_tokens, login_user, register_user, refresh_tokens, logout_user
from src.dependencies import get_current_user
from src.models import User

router = APIRouter(prefix="/auth", tags=["Auth"])

@router.post("/google")
async def google_auth(code: str, response: Response):
    return await exchange_code_for_tokens(code, response=response)

@router.post("/login")
async def login(data: LoginRequest, response: Response):
    return await login_user(email=data.email, password=data.password, response=response)


@router.post("/register")
async def register(data: RegisterRequest, response: Response):
    return await register_user(email=data.email, password=data.password, response=response)

@router.post("/refresh")
async def refresh(response: Response, refresh_token: str = Cookie(None)):
    return await refresh_tokens(refresh_token, response=response)

@router.post("/logout")
async def logout(response: Response, refresh_token: str = Cookie(None)):
    await logout_user(refresh_token, response=response)

    return Response(status_code=204)

@router.get("/me")
async def get_user_info(user: User = Depends(get_current_user)):
    return {
        "email": user.email,
        "first_name": user.first_name,
        "last_name": user.last_name
    }