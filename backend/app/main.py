from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.core.database import database, metadata, engine
from app.models import tables  # noqa: F401 — register tables
from app.api.routes import auth, music


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    metadata.create_all(engine)
    await database.connect()
    print("База данных готова")
    print("Бэкенд запущен")
    yield
    # Shutdown
    await database.disconnect()


app = FastAPI(
    title="AI Music Generator API",
    description="Backend for AI music generation using Suno v5.5",
    version="2.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(music.router)


@app.get("/health")
async def health():
    return {"status": "ok", "version": "2.0.0"}
