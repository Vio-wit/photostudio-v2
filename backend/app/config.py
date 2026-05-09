import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "backend" / "data"
UPLOAD_DIR = BASE_DIR / "backend" / "uploads"
DB_PATH = DATA_DIR / "photostudio.db"

SECRET_KEY = os.getenv("PHOTOSTUDIO_SECRET_KEY", "change-this-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24

LOG_LEVEL = os.getenv("PHOTOSTUDIO_LOG_LEVEL", "INFO").upper()
BASE_URL = os.getenv("PHOTOSTUDIO_BASE_URL", "http://127.0.0.1:8888")
FRONTEND_BASE_URL = os.getenv("PHOTOSTUDIO_FRONTEND_BASE_URL", "http://127.0.0.1:5173")
