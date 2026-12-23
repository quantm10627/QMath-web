import uuid
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import api_router
from app.core.config import get_settings
from app.core.exceptions import register_exception_handlers
from app.db.base import Base
from app.db.seed import seed_database
from app.db.session import AsyncSessionLocal, engine
import app.models  # noqa: F401 - register all ORM models

settings = get_settings()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    # Ensure schema & initial seed exist in local SQLite dev seamlessly
    if settings.APP_ENV == "development":
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        async with AsyncSessionLocal() as db:
            await seed_database(db)
    yield


app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    description="QMath — Nền tảng học Toán Tiểu học tương tác cùng Gia sư Gấu Trúc Pipo",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def attach_request_id(request: Request, call_next):
    req_id = f"req_{uuid.uuid4().hex[:8]}"
    request.state.request_id = req_id
    response = await call_next(request)
    response.headers["X-Request-ID"] = req_id
    return response


register_exception_handlers(app)
app.include_router(api_router, prefix=settings.API_V1_PREFIX)


@app.get("/health", tags=["System"])
async def health_check():
    return {
        "status": "ok",
        "service": settings.APP_NAME,
        "db_engine": "sqlite" if settings.is_sqlite else "postgresql",
        "llm_mode": "gemini" if settings.GEMINI_API_KEY else ("groq" if settings.GROQ_API_KEY else "offline_socratic"),
    }
