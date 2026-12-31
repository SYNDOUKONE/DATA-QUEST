from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.avatars import AvatarAccessory, AvatarColor, AvatarStyle


class UserCreate(BaseModel):
    email: EmailStr
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=8, max_length=72)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class AvatarRead(BaseModel):
    style: AvatarStyle = "funny"
    color: AvatarColor = "violet"
    accessory: AvatarAccessory = "none"


class AvatarUpdate(BaseModel):
    style: AvatarStyle | None = None
    color: AvatarColor | None = None
    accessory: AvatarAccessory | None = None


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    username: str
    is_active: bool
    role: str
    avatar: AvatarRead = Field(default_factory=AvatarRead)
    created_at: datetime


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserRead
