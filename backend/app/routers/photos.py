from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, status
from sqlalchemy.orm import Session

from app.models import Photo, Project, Share, User
from app.schemas import PhotoBatchDelete, PhotoBatchMove, PhotoRead, PhotoUpdate
from app.services import get_current_user, get_db
from app.utils import (
    save_uploaded_file,
    generate_thumbnail,
    analyze_image,
    get_image_dimensions,
    get_photo_url,
)

router = APIRouter(tags=["photos"])

ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "webp"}
MAX_FILE_SIZE = 20 * 1024 * 1024


def get_project_or_404_with_permission(
    project_id: int,
    current_user: User,
    db: Session,
    require_upload: bool = False,
):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    if project.owner_id != current_user.id:
        share = db.query(Share).filter(
            Share.resource_type == "project",
            Share.resource_id == project_id,
            Share.shared_with_user_id == current_user.id,
        ).first()
        if not share:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access to this project is forbidden")
        if require_upload and share.permission not in ["upload", "manage"]:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You don't have permission to upload photos")
    return project


def get_photo_or_404(
    photo_id: int,
    current_user: User,
    db: Session,
):
    photo = db.query(Photo).filter(Photo.id == photo_id, Photo.is_deleted == False).first()
    if not photo:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Photo not found")
    if photo.owner_id != current_user.id:
        share = db.query(Share).filter(
            Share.resource_type == "project",
            Share.resource_id == photo.project_id,
            Share.shared_with_user_id == current_user.id,
        ).first()
        if not share:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access to this photo is forbidden")
    return photo


def validate_file_extension(filename: str):
    ext = filename.split(".")[-1].lower() if "." in filename else ""
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File type not allowed. Allowed types: {', '.join(ALLOWED_EXTENSIONS)}"
        )
    return ext


def prepare_photo_response(photo: Photo):
    data = PhotoRead.model_validate(photo).model_dump()
    data["original_url"] = get_photo_url(photo.original_path)
    data["thumbnail_url"] = get_photo_url(photo.thumbnail_path)
    return data


@router.get("/api/projects/{project_id}/photos", response_model=dict)
def list_photos(
    project_id: int,
    album_id: int | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    project = get_project_or_404_with_permission(project_id, current_user, db)
    
    query = db.query(Photo).filter(Photo.project_id == project_id, Photo.is_deleted == False)
    if album_id:
        query = query.filter(Photo.album_id == album_id)
    
    photos = query.all()
    photo_list = [prepare_photo_response(photo) for photo in photos]
    
    return {
        "success": True,
        "data": photo_list,
        "message": "Photos fetched successfully",
    }


@router.post("/api/projects/{project_id}/photos/upload", response_model=dict)
async def upload_photo(
    project_id: int,
    album_id: int | None = Form(default=None),
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    project = get_project_or_404_with_permission(project_id, current_user, db, require_upload=True)
    
    file_bytes = await file.read()
    if not file_bytes:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Empty file")
    if len(file_bytes) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File too large. Max size: {MAX_FILE_SIZE // (1024*1024)}MB"
        )
    
    ext = validate_file_extension(file.filename or "photo.jpg")
    
    relative_path, full_path = save_uploaded_file(file_bytes, project_id, file.filename or "photo.jpg")
    
    width, height = get_image_dimensions(full_path)
    
    thumbnail_path = generate_thumbnail(full_path, project_id)
    
    analysis_result = analyze_image(full_path)
    
    photo = Photo(
        project_id=project_id,
        album_id=album_id,
        owner_id=current_user.id,
        filename=file.filename or f"photo.{ext}",
        original_path=relative_path,
        thumbnail_path=thumbnail_path,
        file_ext=ext,
        file_size=len(file_bytes),
        width=width,
        height=height,
        is_deleted=False,
        blur_score=analysis_result["blur_score"],
        is_blurry=analysis_result["is_blurry"],
        brightness_score=analysis_result["brightness_score"],
        brightness_level=analysis_result["brightness_level"],
        has_face=analysis_result["has_face"],
        face_count=analysis_result["face_count"],
        content_category=analysis_result["content_category"],
        content_confidence=analysis_result["content_confidence"],
        analysis_status=analysis_result["analysis_status"],
    )
    
    db.add(photo)
    db.commit()
    db.refresh(photo)
    
    return {
        "success": True,
        "data": prepare_photo_response(photo),
        "message": "Photo uploaded successfully",
    }


@router.get("/api/photos/{photo_id}", response_model=dict)
def get_photo(
    photo_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    photo = get_photo_or_404(photo_id, current_user, db)
    return {
        "success": True,
        "data": prepare_photo_response(photo),
        "message": "Photo fetched successfully",
    }


@router.put("/api/photos/{photo_id}", response_model=dict)
def update_photo(
    photo_id: int,
    payload: PhotoUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    photo = get_photo_or_404(photo_id, current_user, db)
    
    if payload.album_id is not None:
        photo.album_id = payload.album_id
    if payload.is_deleted is not None:
        photo.is_deleted = payload.is_deleted
    
    db.commit()
    db.refresh(photo)
    
    return {
        "success": True,
        "data": prepare_photo_response(photo),
        "message": "Photo updated successfully",
    }


@router.delete("/api/photos/{photo_id}", response_model=dict)
def delete_photo(
    photo_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    photo = get_photo_or_404(photo_id, current_user, db)
    
    if photo.owner_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only owner can delete this photo")
    
    photo.is_deleted = True
    db.commit()
    
    return {
        "success": True,
        "data": None,
        "message": "Photo deleted successfully",
    }


@router.post("/api/photos/batch-move", response_model=dict)
def batch_move_photos(
    payload: PhotoBatchMove,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    moved_count = 0
    for photo_id in payload.photo_ids:
        try:
            photo = get_photo_or_404(photo_id, current_user, db)
            if photo.owner_id == current_user.id:
                photo.album_id = payload.album_id
                moved_count += 1
            else:
                share = db.query(Share).filter(
                    Share.resource_type == "project",
                    Share.resource_id == photo.project_id,
                    Share.shared_with_user_id == current_user.id,
                ).first()
                if share and share.permission in ["manage"]:
                    photo.album_id = payload.album_id
                    moved_count += 1
        except Exception:
            continue
    
    db.commit()
    
    if moved_count == 0:
        return {
            "success": True,
            "data": {"moved_count": moved_count},
            "message": "没有照片被移动，可能是权限不足或没有选择任何照片",
        }
    
    return {
        "success": True,
        "data": {"moved_count": moved_count},
        "message": f"成功移动 {moved_count} 张照片",
    }


@router.post("/api/photos/batch-delete", response_model=dict)
def batch_delete_photos(
    payload: PhotoBatchDelete,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    deleted_count = 0
    for photo_id in payload.photo_ids:
        try:
            photo = get_photo_or_404(photo_id, current_user, db)
            if photo.owner_id == current_user.id:
                photo.is_deleted = True
                deleted_count += 1
            else:
                share = db.query(Share).filter(
                    Share.resource_type == "project",
                    Share.resource_id == photo.project_id,
                    Share.shared_with_user_id == current_user.id,
                ).first()
                if share and share.permission in ["manage"]:
                    photo.is_deleted = True
                    deleted_count += 1
        except Exception:
            continue
    
    db.commit()
    
    if deleted_count == 0:
        return {
            "success": True,
            "data": {"deleted_count": deleted_count},
            "message": "没有照片被删除，可能是权限不足或没有选择任何照片",
        }
    
    return {
        "success": True,
        "data": {"deleted_count": deleted_count},
        "message": f"成功删除 {deleted_count} 张照片",
    }
