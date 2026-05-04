from fastapi import APIRouter, HTTPException, status, Depends
from asyncpg import UniqueViolationError
from app.core.database import database
from app.core.security import hash_password, verify_password, create_token
from app.models.tables import users
from app.schemas.user import UserRegister, UserLogin, TokenResponse, UserProfile
from app.api.deps import get_current_user

router = APIRouter(prefix="/api", tags=["auth"])


@router.post("/register", response_model=TokenResponse)
async def register(body: UserRegister):
    if len(body.password) > 72:
        body.password = body.password[:72]
    hashed = hash_password(body.password)
    try:
        user_id = await database.execute(
            users.insert().values(email=body.email, password=hashed)
        )
    except Exception as e:
        if "unique" in str(e).lower() or "23505" in str(e):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email уже зарегистрирован",
            )
        raise HTTPException(status_code=500, detail="Ошибка сервера")

    user = await database.fetch_one(
        users.select().where(users.c.id == user_id)
    )
    token = create_token(user["id"], user["email"])
    return {
        "token": token,
        "user": {"id": user["id"], "email": user["email"], "credits": user["credits"]},
    }


@router.post("/login", response_model=TokenResponse)
async def login(body: UserLogin):
    user = await database.fetch_one(
        users.select().where(users.c.email == body.email)
    )
    if not user or not verify_password(body.password, user["password"]):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Неверный email или пароль",
        )

    token = create_token(user["id"], user["email"])
    return {
        "token": token,
        "user": {"id": user["id"], "email": user["email"], "credits": user["credits"]},
    }


@router.get("/profile", response_model=UserProfile)
async def profile(current_user: dict = Depends(get_current_user)):
    return current_user
