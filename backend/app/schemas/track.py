from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class GenerateRequest(BaseModel):
    prompt: str
    genre: str
    lyrics: Optional[str] = None
    duration: int = 20


class GenerateResponse(BaseModel):
    track_id: int
    request_id: int
    credits_left: int


class StatusResponse(BaseModel):
    status: str
    audio_url: Optional[str] = None


class TrackOut(BaseModel):
    id: int
    prompt: str
    genre: str
    duration: int
    audio_url: Optional[str]
    status: str
    created_at: datetime


class CreditPackage(BaseModel):
    id: int
    name: str
    credits: int
    amount: int
