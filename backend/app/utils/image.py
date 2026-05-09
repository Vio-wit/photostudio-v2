import uuid
from pathlib import Path
from typing import Tuple, Dict

from PIL import Image
import cv2
import numpy as np

from app.config import UPLOAD_DIR, BASE_URL


def get_upload_dir(project_id: int) -> Path:
    upload_dir = Path(UPLOAD_DIR) / "photos" / f"project_{project_id}"
    upload_dir.mkdir(parents=True, exist_ok=True)
    return upload_dir


def generate_unique_filename(original_filename: str) -> Tuple[str, str]:
    ext = Path(original_filename).suffix.lower().lstrip(".")
    if not ext:
        ext = "jpg"
    unique_name = f"{uuid.uuid4().hex}"
    return unique_name, ext


def save_uploaded_file(file_bytes: bytes, project_id: int, filename: str) -> Tuple[str, str]:
    upload_dir = get_upload_dir(project_id)
    unique_name, ext = generate_unique_filename(filename)
    
    original_filename = f"{unique_name}.{ext}"
    original_path = upload_dir / original_filename
    
    with open(original_path, "wb") as f:
        f.write(file_bytes)
    
    relative_path = f"photos/project_{project_id}/{original_filename}"
    return relative_path, str(original_path)


def generate_thumbnail(original_path: str, project_id: int, max_size: int = 400) -> str:
    upload_dir = get_upload_dir(project_id)
    
    original_pil = Image.open(original_path)
    original_pil.thumbnail((max_size, max_size))
    
    filename = Path(original_path).stem
    ext = Path(original_path).suffix.lstrip(".")
    thumbnail_filename = f"{filename}_thumb.{ext}"
    thumbnail_path = upload_dir / thumbnail_filename
    
    original_pil.save(thumbnail_path, quality=85, optimize=True)
    
    return f"photos/project_{project_id}/{thumbnail_filename}"


def analyze_image(image_path: str) -> Dict:
    try:
        img = cv2.imread(image_path)
        if img is None:
            return {
                "blur_score": None,
                "is_blurry": None,
                "brightness_score": None,
                "brightness_level": None,
                "analysis_status": "failed"
            }
        
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
        is_blurry = laplacian_var < 100
        
        brightness_mean = gray.mean() / 255.0
        if brightness_mean < 0.25:
            brightness_level = "dark"
        elif brightness_mean > 0.8:
            brightness_level = "bright"
        else:
            brightness_level = "normal"
        
        return {
            "blur_score": float(laplacian_var),
            "is_blurry": is_blurry,
            "brightness_score": float(brightness_mean),
            "brightness_level": brightness_level,
            "analysis_status": "done"
        }
    except Exception:
        return {
            "blur_score": None,
            "is_blurry": None,
            "brightness_score": None,
            "brightness_level": None,
            "analysis_status": "failed"
        }


def get_image_dimensions(image_path: str) -> Tuple[int, int]:
    try:
        with Image.open(image_path) as img:
            return img.width, img.height
    except Exception:
        return None, None


def get_photo_url(relative_path: str | None) -> str | None:
    if not relative_path:
        return None
    return f"{BASE_URL}/uploads/{relative_path}"

