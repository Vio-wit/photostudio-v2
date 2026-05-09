from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.config import BASE_DIR
from app.models import User
from app.services import get_current_user

router = APIRouter(prefix="/api/debug", tags=["debug"])


def _require_admin(user: User) -> None:
    if user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin permission required",
        )


def _tail_lines(path: Path, lines: int) -> list[str]:
    if not path.exists():
        return [f"log file not found: {path.name}"]
    text = path.read_text(encoding="utf-8", errors="replace")
    return text.splitlines()[-lines:]


@router.get("/logs")
def get_logs(
    lines: int = Query(default=80, ge=20, le=500),
    current_user: User = Depends(get_current_user),
) -> dict:
    _require_admin(current_user)
    log_dir = BASE_DIR / "backend" / "logs"
    backend_console = log_dir / "backend-console.log"
    frontend_console = log_dir / "frontend-console.log"
    backend_structured = log_dir / "backend.log"

    return {
        "success": True,
        "data": {
            "backend_console": _tail_lines(backend_console, lines),
            "frontend_console": _tail_lines(frontend_console, lines),
            "backend_structured": _tail_lines(backend_structured, lines),
        },
        "message": "Logs fetched",
    }

