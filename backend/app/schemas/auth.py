from datetime import datetime
from typing import List, Literal, Optional
from pydantic import BaseModel, EmailStr, Field


class ParentRegisterIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6, max_length=100)
    full_name: str = Field(min_length=2, max_length=120)


class StudentRegisterIn(BaseModel):
    username: str = Field(min_length=3, max_length=40, pattern=r"^[a-zA-Z0-9_.-]+$")
    password: str = Field(min_length=4, max_length=100)
    full_name: str = Field(min_length=2, max_length=120)
    preferred_textbook: Literal["KNTT", "CTST", "CD"] = "KNTT"


class LoginIn(BaseModel):
    identifier: str = Field(min_length=2, max_length=255)
    password: str = Field(min_length=1, max_length=100)


class RefreshIn(BaseModel):
    refresh_token: str = Field(min_length=10)


class ForgotPasswordIn(BaseModel):
    email: EmailStr


class PreferencesUpdateIn(BaseModel):
    preferred_textbook: Optional[Literal["KNTT", "CTST", "CD"]] = None
    full_name: Optional[str] = Field(default=None, min_length=2, max_length=120)


class StudentProfileOut(BaseModel):
    grade_id: Optional[int] = None
    preferred_textbook: str = "KNTT"
    total_xp: int = 0
    weekly_xp: int = 0
    level: int = 1
    star_balance: int = 0
    current_streak: int = 0
    longest_streak: int = 0
    equipped_hat_key: Optional[str] = None
    equipped_glasses_key: Optional[str] = None
    equipped_outfit_key: Optional[str] = None
    equipped_frame_key: Optional[str] = None


class UserOut(BaseModel):
    id: str
    role: str
    username: Optional[str] = None
    email: Optional[str] = None
    full_name: str
    avatar_url: Optional[str] = None
    is_active: bool
    student_profile: Optional[StudentProfileOut] = None


class TokenResponseOut(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: UserOut


class InviteCodeOut(BaseModel):
    invite_code: str
    expires_at: datetime
