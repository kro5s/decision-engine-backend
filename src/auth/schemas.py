from typing import Annotated

from pydantic import BaseModel, EmailStr, Field

from src.auth.constants import MAX_PASSWORD_LENGTH

Password = Annotated[str, Field(min_length=8, max_length=MAX_PASSWORD_LENGTH)]

class LoginRequest(BaseModel):
    email: EmailStr
    password: Password

class RegisterRequest(BaseModel):
    email: EmailStr
    password: Password