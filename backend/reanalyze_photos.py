import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database import Base
from app.models import Photo
from app.utils.image import analyze_image
from app.config import DB_SERVER, DB_NAME, DB_USER, DB_PASSWORD

connection_string = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_SERVER}/{DB_NAME}"
engine = create_engine(connection_string)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def main():
    db = SessionLocal()
    
    photos = db.query(Photo).filter(Photo.is_deleted == False).all()
    print(f"Found {len(photos)} photos to re-analyze")
    
    for photo in photos:
        original_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "uploads", photo.original_path)
        
        if not os.path.exists(original_path):
            original_path_lower = original_path.lower()
            if os.path.exists(original_path_lower):
                original_path = original_path_lower
        
        if os.path.exists(original_path):
            print(f"Analyzing photo {photo.id}: {photo.filename}")
            analysis = analyze_image(original_path)
            
            photo.has_face = analysis.get("has_face")
            photo.face_count = analysis.get("face_count")
            photo.content_category = analysis.get("content_category")
            photo.content_confidence = analysis.get("content_confidence")
            photo.analysis_status = analysis.get("analysis_status")
            
            db.commit()
            print(f"  -> Category: {photo.content_category}, Confidence: {photo.content_confidence}")
        else:
            print(f"  -> File not found: {original_path}")
    
    db.close()
    print("Done!")

if __name__ == "__main__":
    main()