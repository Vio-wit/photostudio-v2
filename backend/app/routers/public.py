from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import and_
from sqlalchemy.orm import Session

from app.services import get_db
from app.models import Album, AlbumKey, Photo, Selection
from app.schemas import PublicSelectionCreate, SelectionRead
from app.utils import get_photo_url

router = APIRouter(tags=["public"])


def validate_album_key(key: str, db: Session):
    """验证相册密钥是否有效"""
    album_key = db.query(AlbumKey).filter(AlbumKey.key == key).first()
    if not album_key:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Invalid key")
    if not album_key.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="This key is disabled")
    if album_key.expires_at and album_key.expires_at < datetime.utcnow():
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="This key has expired")
    return album_key


def prepare_photo_response(photo: Photo):
    """为照片添加完整的 URL"""
    from app.schemas import PhotoRead
    data = PhotoRead.model_validate(photo).model_dump()
    data["original_url"] = get_photo_url(photo.original_path)
    data["thumbnail_url"] = get_photo_url(photo.thumbnail_path)
    return data


@router.post("/api/public/album/access")
def access_album_with_key(key_payload: dict, db: Session = Depends(get_db)) -> dict:
    """通过密钥访问相册"""
    key_str = key_payload.get("key")
    if not key_str:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Key is required")
    album_key = validate_album_key(key_str, db)
    album = db.query(Album).filter(Album.id == album_key.album_id).first()
    return {
        "success": True,
        "data": {
            "key": album_key.key,
            "album_id": album.id,
            "album_name": album.name,
            "allow_download": album_key.allow_download,
            "allow_selection": album_key.allow_selection,
            "allow_comment": album_key.allow_comment,
        },
        "message": "Access granted",
    }


@router.get("/api/public/album/{key}")
def get_public_album(key: str, db: Session = Depends(get_db)) -> dict:
    """获取公开相册信息"""
    album_key = validate_album_key(key, db)
    album = db.query(Album).filter(Album.id == album_key.album_id).first()
    return {
        "success": True,
        "data": {
            "album_id": album.id,
            "album_name": album.name,
            "allow_download": album_key.allow_download,
            "allow_selection": album_key.allow_selection,
            "allow_comment": album_key.allow_comment,
        },
        "message": "Album fetched successfully",
    }


@router.get("/api/public/album/{key}/photos")
def get_public_album_photos(key: str, db: Session = Depends(get_db)) -> dict:
    """获取公开相册的照片"""
    album_key = validate_album_key(key, db)
    photos = db.query(Photo).filter(
        Photo.album_id == album_key.album_id,
        Photo.is_deleted == False
    ).all()
    photo_list = [prepare_photo_response(photo) for photo in photos]
    return {
        "success": True,
        "data": photo_list,
        "message": "Photos fetched successfully",
    }


@router.get("/api/public/album/{key}/selections")
def get_public_album_selections(key: str, db: Session = Depends(get_db)) -> dict:
    """获取公开相册的选片记录"""
    album_key = validate_album_key(key, db)
    selections = db.query(Selection).filter(
        Selection.album_key_id == album_key.id
    ).all()
    selection_list = [SelectionRead.model_validate(sel).model_dump() for sel in selections]
    return {
        "success": True,
        "data": selection_list,
        "message": "Selections fetched successfully",
    }


@router.post("/api/public/photos/{photo_id}/selection")
def save_public_photo_selection(
    photo_id: int,
    selection_data: PublicSelectionCreate,
    db: Session = Depends(get_db)
) -> dict:
    """保存公开相册的选片记录"""
    key = selection_data.key
    album_key = validate_album_key(key, db)
    
    # 验证照片是否存在且属于该相册
    photo = db.query(Photo).filter(
        Photo.id == photo_id,
        Photo.album_id == album_key.album_id,
        Photo.is_deleted == False
    ).first()
    if not photo:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Photo not found in this album")
    
    # 检查是否已存在选片记录
    existing_selection = db.query(Selection).filter(
        and_(
            Selection.photo_id == photo_id,
            Selection.album_key_id == album_key.id
        )
    ).first()
    
    if existing_selection:
        # 更新现有记录
        if selection_data.visitor_name is not None:
            existing_selection.visitor_name = selection_data.visitor_name
        if selection_data.is_favorite is not None:
            existing_selection.is_favorite = selection_data.is_favorite
        if selection_data.is_retouch_candidate is not None:
            existing_selection.is_retouch_candidate = selection_data.is_retouch_candidate
        if selection_data.is_rejected is not None:
            existing_selection.is_rejected = selection_data.is_rejected
        if selection_data.comment is not None:
            existing_selection.comment = selection_data.comment
        db.commit()
        db.refresh(existing_selection)
        return {
            "success": True,
            "data": SelectionRead.model_validate(existing_selection).model_dump(),
            "message": "Selection updated successfully",
        }
    else:
        # 创建新记录
        new_selection = Selection(
            photo_id=photo_id,
            album_key_id=album_key.id,
            visitor_name=selection_data.visitor_name,
            is_favorite=selection_data.is_favorite,
            is_retouch_candidate=selection_data.is_retouch_candidate,
            is_rejected=selection_data.is_rejected,
            comment=selection_data.comment,
        )
        db.add(new_selection)
        db.commit()
        db.refresh(new_selection)
        return {
            "success": True,
            "data": SelectionRead.model_validate(new_selection).model_dump(),
            "message": "Selection saved successfully",
        }


@router.get("/api/public/album/{key}/summary")
def get_public_album_summary(key: str, db: Session = Depends(get_db)) -> dict:
    """获取公开相册的摘要信息"""
    album_key = validate_album_key(key, db)
    
    # 统计照片总数
    total_photos = db.query(Photo).filter(
        Photo.album_id == album_key.album_id,
        Photo.is_deleted == False
    ).count()
    
    # 统计选片记录
    selections = db.query(Selection).filter(
        Selection.album_key_id == album_key.id
    ).all()
    
    selected_photos = len(set(sel.photo_id for sel in selections))
    favorite_photos = sum(1 for sel in selections if sel.is_favorite)
    rejected_photos = sum(1 for sel in selections if sel.is_rejected)
    
    return {
        "success": True,
        "data": {
            "total_photos": total_photos,
            "selected_photos": selected_photos,
            "favorite_photos": favorite_photos,
            "rejected_photos": rejected_photos,
        },
        "message": "Summary fetched successfully",
    }
