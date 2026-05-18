import os
import uuid
from pathlib import Path
from typing import Dict, Tuple

import cv2
from PIL import Image

try:
    from ultralytics import YOLO
except ImportError:
    YOLO = None

from app.config import UPLOAD_DIR, BASE_URL

MODEL_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
    "yolov8n.pt",
)
model = None
FACE_CASCADE_PATH = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"


def get_yolo_model():
    global model

    if model is not None:
        return model

    if YOLO is None:
        return None

    for candidate in (MODEL_PATH, "yolov8n.pt"):
        try:
            model = YOLO(candidate)
            return model
        except Exception:
            continue

    return None

YOLO_TO_SYSTEM_CATEGORY_MAP = {
    "person": None,
    "bicycle": None,
    "car": None,
    "motorcycle": None,
    "airplane": None,
    "bus": None,
    "train": None,
    "truck": None,
    "boat": None,
    "traffic light": None,
    "fire hydrant": None,
    "stop sign": None,
    "parking meter": None,
    "bench": None,
    "bird": "bird",
    "cat": "cat",
    "dog": "dog",
    "horse": "animal",
    "sheep": "animal",
    "cow": "animal",
    "elephant": "animal",
    "bear": "animal",
    "zebra": "animal",
    "giraffe": "animal",
    "backpack": None,
    "umbrella": None,
    "handbag": None,
    "tie": None,
    "suitcase": None,
    "frisbee": None,
    "skis": None,
    "snowboard": None,
    "sports ball": None,
    "kite": None,
    "baseball bat": None,
    "baseball glove": None,
    "skateboard": None,
    "surfboard": None,
    "tennis racket": None,
    "bottle": None,
    "wine glass": None,
    "cup": None,
    "fork": None,
    "knife": None,
    "spoon": None,
    "bowl": None,
    "banana": None,
    "apple": None,
    "sandwich": None,
    "orange": None,
    "broccoli": None,
    "carrot": None,
    "hot dog": None,
    "pizza": None,
    "donut": None,
    "cake": None,
    "chair": None,
    "couch": None,
    "potted plant": "plant",
    "bed": None,
    "dining table": None,
    "toilet": None,
    "tv": None,
    "laptop": None,
    "mouse": None,
    "remote": None,
    "keyboard": None,
    "cell phone": None,
    "microwave": None,
    "oven": None,
    "toaster": None,
    "sink": None,
    "refrigerator": None,
    "book": None,
    "clock": None,
    "vase": None,
    "scissors": None,
    "teddy bear": None,
    "hair drier": None,
    "toothbrush": None,
    "flower": "flower",
}

SYSTEM_CATEGORIES = ["flower", "bird", "rabbit", "dog", "cat", "animal", "plant", "tree", "sky"]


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


def detect_faces(image_path: str) -> Tuple[bool, int]:
    try:
        img = cv2.imread(image_path)
        if img is None:
            return None, None

        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        face_cascade = cv2.CascadeClassifier(FACE_CASCADE_PATH)
        if face_cascade.empty():
            return None, None

        faces = face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(30, 30),
        )
        face_count = int(len(faces))
        return face_count > 0, face_count
    except Exception:
        return None, None


def detect_content_category_yolo(image_path: str) -> tuple[str | None, float | None]:
    try:
        yolo_model = get_yolo_model()
        if yolo_model is None:
            return None, None

        results = yolo_model(image_path, verbose=False)
        
        if not results or not results[0].boxes:
            return None, None
        
        detected_categories = []
        
        for box in results[0].boxes:
            cls_id = int(box.cls[0])
            yolo_category = results[0].names[cls_id]
            confidence = float(box.conf[0])
            
            system_category = YOLO_TO_SYSTEM_CATEGORY_MAP.get(yolo_category)
            
            if system_category:
                detected_categories.append((system_category, confidence))
        
        if not detected_categories:
            return None, None
        
        detected_categories.sort(key=lambda x: x[1], reverse=True)
        
        return detected_categories[0]
    except Exception:
        return None, None


def detect_content_category_hsv(image_path: str) -> tuple[str | None, float | None]:
    try:
        img = cv2.imread(image_path)
        if img is None:
            return None, None

        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        h, s, v = cv2.split(hsv)
        
        saturation_mean = s.mean() / 255.0
        value_mean = v.mean() / 255.0
        
        category_features = {
            "rabbit": {
                "hue_ranges": [[(0, 15)], [(165, 180)]],
                "min_saturation": 0.05,
                "min_value": 0.6,
            },
            "tree": {
                "hue_ranges": [[(40, 100)]],
                "min_saturation": 0.15,
            },
            "sky": {
                "hue_ranges": [[(80, 170)]],
                "min_saturation": 0.2,
                "min_value": 0.5,
            },
        }
        
        def count_hue_in_range(hue_channel, ranges):
            count = 0
            for range_group in ranges:
                for r in range_group:
                    lower, upper = r
                    if lower < upper:
                        mask = cv2.inRange(hue_channel, lower, upper)
                    else:
                        mask1 = cv2.inRange(hue_channel, lower, 180)
                        mask2 = cv2.inRange(hue_channel, 0, upper)
                        mask = cv2.bitwise_or(mask1, mask2)
                    count += cv2.countNonZero(mask)
            return count

        total_pixels = h.size
        scores = {}
        
        for category, features in category_features.items():
            count = count_hue_in_range(h, features["hue_ranges"])
            
            valid = True
            if "min_saturation" in features and saturation_mean < features["min_saturation"]:
                valid = False
            if "min_value" in features and value_mean < features["min_value"]:
                valid = False
            
            if valid:
                scores[category] = count
            else:
                scores[category] = 0
        
        if not scores:
            return None, None
        
        max_count = max(scores.values())
        max_category = max(scores, key=scores.get)
        
        min_threshold = total_pixels * 0.01
        
        if max_count < min_threshold:
            return None, None
        
        confidence = max_count / (total_pixels * 0.15)
        
        return max_category, min(confidence, 1.0)
    except Exception:
        return None, None


def detect_content_category(image_path: str) -> tuple[str | None, float | None]:
    yolo_category, yolo_confidence = detect_content_category_yolo(image_path)
    
    if yolo_category is not None and yolo_confidence >= 0.3:
        return yolo_category, yolo_confidence
    
    return detect_content_category_hsv(image_path)


def analyze_image(image_path: str) -> Dict:
    try:
        img = cv2.imread(image_path)
        if img is None:
            return {
                "blur_score": None,
                "is_blurry": None,
                "brightness_score": None,
                "brightness_level": None,
                "has_face": None,
                "face_count": None,
                "content_category": None,
                "content_confidence": None,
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
        
        has_face, face_count = detect_faces(image_path)
        content_category, content_confidence = detect_content_category(image_path)
        
        return {
            "blur_score": float(laplacian_var),
            "is_blurry": is_blurry,
            "brightness_score": float(brightness_mean),
            "brightness_level": brightness_level,
            "has_face": has_face,
            "face_count": face_count,
            "content_category": content_category,
            "content_confidence": content_confidence,
            "analysis_status": "done"
        }
    except Exception:
        return {
            "blur_score": None,
            "is_blurry": None,
            "brightness_score": None,
            "brightness_level": None,
            "has_face": None,
            "face_count": None,
            "content_category": None,
            "content_confidence": None,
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
