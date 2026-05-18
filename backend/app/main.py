from pathlib import Path
import logging
import time
import uuid

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session

from app.config import BASE_URL, FRONTEND_BASE_URL, UPLOAD_DIR
from app.database import Base, SessionLocal, engine
from app.logging_setup import setup_logging
from app.models import User
from app.routers import (
    albums_router,
    auth_router,
    bookings_router,
    packages_router,
    photos_router,
    projects_router,
    public_router,
    shares_router,
    debug_router,
    users_router,
)
from app.utils import get_password_hash

logger = logging.getLogger("photostudio.api")

BASE_DIR = Path(__file__).resolve().parents[2]
app = FastAPI(title="PhotoStudio v2 API")

ALLOWED_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:5174",
    "http://127.0.0.1:5174",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def request_logging_middleware(request: Request, call_next):
    request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
    start = time.perf_counter()
    try:
        response = await call_next(request)
    except Exception:
        elapsed = (time.perf_counter() - start) * 1000
        logger.exception(
            "request_failed request_id=%s method=%s path=%s elapsed_ms=%.2f",
            request_id,
            request.method,
            request.url.path,
            elapsed,
            extra={
                "request_id": request_id,
                "method": request.method,
                "path": request.url.path,
                "elapsed_ms": round(elapsed, 2),
            },
        )
        raise

    elapsed = (time.perf_counter() - start) * 1000
    logger.info(
        "request request_id=%s method=%s path=%s status=%s elapsed_ms=%.2f",
        request_id,
        request.method,
        request.url.path,
        response.status_code,
        elapsed,
        extra={
            "request_id": request_id,
            "method": request.method,
            "path": request.url.path,
            "status_code": response.status_code,
            "elapsed_ms": round(elapsed, 2),
        },
    )
    response.headers["X-Request-ID"] = request_id
    return response


app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")
app.include_router(auth_router)
app.include_router(projects_router)
app.include_router(shares_router)
app.include_router(albums_router)
app.include_router(public_router)
app.include_router(photos_router)
app.include_router(packages_router)
app.include_router(bookings_router)
app.include_router(debug_router)
app.include_router(users_router)


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    request_id = request.headers.get("X-Request-ID")
    logger.warning(
        "http_exception request_id=%s method=%s path=%s status=%s detail=%s",
        request_id,
        request.method,
        request.url.path,
        exc.status_code,
        exc.detail,
    )
    return JSONResponse(
        status_code=exc.status_code,
        content={"success": False, "detail": exc.detail, "request_id": request_id},
    )


@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    request_id = request.headers.get("X-Request-ID")
    logger.exception(
        "unhandled_exception request_id=%s method=%s path=%s",
        request_id,
        request.method,
        request.url.path,
    )
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "detail": "Internal Server Error",
            "request_id": request_id,
        },
    )


def seed_default_users(db: Session) -> None:
    defaults = [
        ("admin", "admin123", "admin"),
        ("owner", "owner123", "owner"),
        ("photographer", "photo123", "photographer"),
        ("customer", "customer123", "customer"),
    ]

    for username, password, role in defaults:
        exists = db.query(User).filter(User.username == username).first()
        if exists:
            continue
        db.add(
            User(
                username=username,
                password_hash=get_password_hash(password),
                role=role,
                is_active=True,
            )
        )
    db.commit()


@app.on_event("startup")
def on_startup() -> None:
    setup_logging(UPLOAD_DIR.parent / "logs")
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_default_users(db)
        logger.info("startup_complete default_users_seeded=true")
    finally:
        db.close()


@app.get("/api/health")
def health_check() -> dict:
    return {"success": True, "data": {"status": "ok"}, "message": "service is healthy"}


@app.get("/")
def root() -> dict:
    return {
        "success": True,
        "data": {
            "name": "PhotoStudio v2 API",
            "docs": f"{BASE_URL}/docs",
            "health": f"{BASE_URL}/api/health",
            "gallery": f"{FRONTEND_BASE_URL}/customer/gallery/:key",
        },
        "message": "API is running",
    }


@app.get("/api/help/zh")
def api_help_zh() -> dict:
    return {
        "success": True,
        "data": {
            "说明": "中文接口导航",
            "登录": {
                "url": "/api/auth/login",
                "method": "POST",
                "body": {"username": "admin", "password": "admin123"},
            },
            "当前用户": {"url": "/api/auth/me", "method": "GET", "auth": "Bearer token"},
            "健康检查": {"url": "/api/health", "method": "GET"},
            "日志面板接口": {"url": "/api/debug/logs?lines=120", "method": "GET", "auth": "admin"},
            "文档": "/docs",
        },
        "message": "中文帮助已生成",
    }
