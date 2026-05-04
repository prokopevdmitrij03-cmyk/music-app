from fastapi import APIRouter, HTTPException, status, Depends
from typing import List
from app.core.database import database
from app.models.tables import users, tracks
from app.schemas.track import (
    GenerateRequest,
    GenerateResponse,
    StatusResponse,
    TrackOut,
    CreditPackage,
)
from app.services.genapi import genapi_client
from app.api.deps import get_current_user

router = APIRouter(prefix="/api", tags=["music"])

PACKAGES: List[CreditPackage] = [
    CreditPackage(id=1, name="10 генераций", credits=10, amount=99),
    CreditPackage(id=2, name="50 генераций", credits=50, amount=399),
    CreditPackage(id=3, name="200 генераций", credits=200, amount=999),
]


@router.post("/generate", response_model=GenerateResponse)
async def generate(
    body: GenerateRequest,
    current_user: dict = Depends(get_current_user),
):
    if not body.prompt or not body.prompt.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Введи название или стиль трека",
        )

    if current_user["credits"] <= 0:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Нет кредитов. Купи пакет генераций!",
        )

    if not current_user["is_premium"] and body.duration > 20:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Бесплатно доступно только до 20 секунд",
        )

    data = await genapi_client.generate_music(
        title=body.prompt[:80],
        tags=body.genre,
        prompt=body.lyrics or body.prompt,
    )

    print(f"GenAPI response: {data}")

    if "error" in data and data["error"]:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(data.get("error", "Ошибка GenAPI")),
        )

    request_id = data.get("request_id")
    if not request_id:
        raise HTTPException(status_code=502, detail="GenAPI не вернул request_id")

    # Списываем кредит
    await database.execute(
        users.update()
        .where(users.c.id == current_user["id"])
        .values(credits=current_user["credits"] - 1)
    )

    # Сохраняем трек
    track_id = await database.execute(
        tracks.insert().values(
            user_id=current_user["id"],
            prompt=body.prompt,
            genre=body.genre,
            duration=body.duration,
            request_id=str(request_id),
            status="processing",
        )
    )

    return GenerateResponse(
        track_id=track_id,
        request_id=request_id,
        credits_left=current_user["credits"] - 1,
    )


@router.get("/status/{request_id}", response_model=StatusResponse)
async def check_status(
    request_id: str,
    current_user: dict = Depends(get_current_user),
):
    data = await genapi_client.get_status(request_id)
    print(f"Status check: {data}")

    if data.get("error"):
        return StatusResponse(status="error")

    if data.get("status") == "success" and data.get("result"):
        audio_url = data["result"][0]
        await database.execute(
            tracks.update()
            .where(tracks.c.request_id == request_id)
            .values(audio_url=audio_url, status="success")
        )
        return StatusResponse(status="success", audio_url=audio_url)

    return StatusResponse(status=data.get("status", "processing"))


@router.get("/history", response_model=List[TrackOut])
async def history(current_user: dict = Depends(get_current_user)):
    rows = await database.fetch_all(
        tracks.select()
        .where(tracks.c.user_id == current_user["id"])
        .order_by(tracks.c.created_at.desc())
        .limit(20)
    )
    return [dict(r) for r in rows]


@router.get("/packages", response_model=List[CreditPackage])
async def packages():
    return PACKAGES
