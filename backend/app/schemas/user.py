from pydantic import BaseModel, EmailStr


class UserRegister(BaseModel):
    email: EmailStr
    password: str


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserOut(BaseModel):
    id: int
    email: str
    credits: int


class TokenResponse(BaseModel):
    token: str
    user: UserOut


class UserProfile(BaseModel):
    id: int
    email: str
    credits: int
    is_premium: bool
