from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app import models
from app.config import settings
from app.database import Base, SessionLocal, engine
from app.routers import admin, ai, auth, community, gamification, health, learning, practice, subscriptions
from app.seed import seed_database


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        seed_database(db)
    yield


app = FastAPI(
    title=settings.app_name,
    version="0.7.0",
    description="DATA QUEST API — Learning, AI, freemium, administration and practical environment",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api")
app.include_router(health.router, prefix="/api")
app.include_router(learning.router, prefix="/api")
app.include_router(gamification.router, prefix="/api")
app.include_router(ai.router, prefix="/api")
app.include_router(subscriptions.router, prefix="/api")
app.include_router(admin.router, prefix="/api")
app.include_router(community.router, prefix="/api")
app.include_router(practice.router, prefix="/api")


@app.get("/", tags=["root"])
def root() -> dict[str, str]:
    return {"message": "DATA QUEST API", "docs": "/docs"}
