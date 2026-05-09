from app.routers.auth import router as auth_router
from app.routers.projects import router as projects_router
from app.routers.shares import router as shares_router
from app.routers.albums import router as albums_router
from app.routers.public import router as public_router
from app.routers.photos import router as photos_router
from app.routers.packages import router as packages_router
from app.routers.bookings import router as bookings_router
from app.routers.debug import router as debug_router
from app.routers.users import router as users_router

__all__ = [
    "auth_router",
    "projects_router",
    "shares_router",
    "albums_router",
    "public_router",
    "photos_router",
    "packages_router",
    "bookings_router",
    "debug_router",
    "users_router",
]
