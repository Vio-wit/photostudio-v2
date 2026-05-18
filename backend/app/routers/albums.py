import random
import string

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.config import FRONTEND_BASE_URL
from app.models import Album, AlbumKey, Project, Share, User, Selection, Photo
from app.schemas import AlbumCreate, AlbumRead, AlbumUpdate, AlbumKeyCreate, AlbumKeyRead, SelectionRead
from app.services import get_current_user, get_db

router = APIRouter(tags=["albums"])


def get_album_or_404(
    album_id: int,
    current_user: User,
    db: Session,
) -> tuple[Album, Share | None]:
    """获取相册并检查权限"""
    album = db.query(Album).filter(Album.id == album_id).first()
    if not album:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Album not found")

    share = None
    if album.owner_id != current_user.id:
        # 检查是否是项目所有者
        share = db.query(Share).filter(
            Share.resource_type == "album",
            Share.resource_id == album_id,
            Share.shared_with_user_id == current_user.id,
        ).first()
        if not share:
            project = db.query(Project).filter(Project.id == album.project_id).first()
            if project and project.owner_id != current_user.id:
                project_share = db.query(Share).filter(
                    Share.resource_type == "project",
                    Share.resource_id == project.id,
                    Share.shared_with_user_id == current_user.id,
                ).first()
                if not project_share:
                    raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access to this album is forbidden")

    return album, share


def generate_random_key(length: int = 8) -> str:
    """生成随机密钥"""
    chars = string.ascii_uppercase + string.digits
    return "".join(random.choice(chars) for _ in range(length))


@router.get("/api/projects/{project_id}/albums", response_model=dict)
def list_albums(
    project_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    """获取项目下的所有相册"""
    # 检查项目权限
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

    albums = db.query(Album).filter(Album.project_id == project_id).all()
    album_data = []
    for album in albums:
        item = AlbumRead.model_validate(album).model_dump()
        item["photo_count"] = db.query(Photo).filter(Photo.album_id == album.id, Photo.is_deleted == False).count()
        item["key_count"] = db.query(AlbumKey).filter(AlbumKey.album_id == album.id).count()
        item["access_type"] = "owner" if album.owner_id == current_user.id else "shared"
        album_data.append(item)
    return {
        "success": True,
        "data": album_data,
        "message": "Albums fetched successfully",
    }


@router.post("/api/projects/{project_id}/albums", response_model=dict)
def create_album(
    project_id: int,
    payload: AlbumCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    """创建新相册"""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    if project.owner_id != current_user.id:
        share = db.query(Share).filter(
            Share.resource_type == "project",
            Share.resource_id == project_id,
            Share.shared_with_user_id == current_user.id,
        ).first()
        if not share or share.permission not in ["upload", "manage"]:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You don't have permission to create albums")

    album = Album(
        name=payload.name,
        type=payload.type,
        project_id=project_id,
        owner_id=current_user.id,
        allow_download=payload.allow_download,
    )
    db.add(album)
    db.commit()
    db.refresh(album)
    return {
        "success": True,
        "data": AlbumRead.model_validate(album).model_dump(),
        "message": "Album created successfully",
    }


@router.get("/api/albums/{album_id}", response_model=dict)
def get_album(
    album_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    """获取单个相册详情"""
    album, _ = get_album_or_404(album_id, current_user, db)
    return {
        "success": True,
        "data": AlbumRead.model_validate(album).model_dump(),
        "message": "Album fetched successfully",
    }


@router.put("/api/albums/{album_id}", response_model=dict)
def update_album(
    album_id: int,
    payload: AlbumUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    """更新相册"""
    album, share = get_album_or_404(album_id, current_user, db)
    if album.owner_id != current_user.id:
        if not share or share.permission not in ["manage"]:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You don't have permission to edit this album")

    if payload.name is not None:
        album.name = payload.name
    if payload.type is not None:
        album.type = payload.type
    if payload.allow_download is not None:
        album.allow_download = payload.allow_download

    db.commit()
    db.refresh(album)
    return {
        "success": True,
        "data": AlbumRead.model_validate(album).model_dump(),
        "message": "Album updated successfully",
    }


@router.delete("/api/albums/{album_id}", response_model=dict)
def delete_album(
    album_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    """删除相册"""
    album, _ = get_album_or_404(album_id, current_user, db)
    if album.owner_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only owner can delete this album")

    db.delete(album)
    db.commit()
    return {"success": True, "data": None, "message": "Album deleted successfully"}


# 相册密钥相关路由
@router.post("/api/albums/{album_id}/keys", response_model=dict)
def create_album_key(
    album_id: int,
    payload: AlbumKeyCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    """创建相册密钥"""
    album, share = get_album_or_404(album_id, current_user, db)
    if album.owner_id != current_user.id:
        if not share or share.permission not in ["manage"]:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You don't have permission to manage keys")

    key = generate_random_key()
    album_key = AlbumKey(
        album_id=album_id,
        created_by=current_user.id,
        key=key,
        allow_download=payload.allow_download,
        allow_selection=payload.allow_selection,
        allow_comment=payload.allow_comment,
        expires_at=payload.expires_at,
        is_active=True,
    )
    db.add(album_key)
    db.commit()
    db.refresh(album_key)

    key_data = AlbumKeyRead.model_validate(album_key).model_dump()
    key_data["access_url"] = f"{FRONTEND_BASE_URL}/customer/gallery/{key}"
    return {
        "success": True,
        "data": key_data,
        "message": "Album key created successfully",
    }


@router.get("/api/albums/{album_id}/keys", response_model=dict)
def list_album_keys(
    album_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    """获取相册的所有密钥"""
    album, share = get_album_or_404(album_id, current_user, db)
    if album.owner_id != current_user.id:
        if not share or share.permission not in ["manage"]:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You don't have permission to view keys")

    keys = db.query(AlbumKey).filter(AlbumKey.album_id == album_id).all()
    key_list = []
    for key in keys:
        key_data = AlbumKeyRead.model_validate(key).model_dump()
        key_data["access_url"] = f"{FRONTEND_BASE_URL}/customer/gallery/{key.key}"
        key_list.append(key_data)
    return {
        "success": True,
        "data": key_list,
        "message": "Album keys fetched successfully",
    }


@router.post("/api/album-keys/{key_id}/disable", response_model=dict)
def disable_album_key(
    key_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    """停用相册密钥"""
    album_key = db.query(AlbumKey).filter(AlbumKey.id == key_id).first()
    if not album_key:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Album key not found")
    album, share = get_album_or_404(album_key.album_id, current_user, db)
    if album.owner_id != current_user.id:
        if not share or share.permission not in ["manage"]:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You don't have permission to manage keys")
    album_key.is_active = False
    db.commit()
    db.refresh(album_key)
    key_data = AlbumKeyRead.model_validate(album_key).model_dump()
    key_data["access_url"] = f"{FRONTEND_BASE_URL}/customer/gallery/{album_key.key}"
    return {
        "success": True,
        "data": key_data,
        "message": "Album key disabled successfully",
    }


@router.post("/api/album-keys/{key_id}/reset", response_model=dict)
def reset_album_key(
    key_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    """重置相册密钥（生成新的密钥字符串）"""
    album_key = db.query(AlbumKey).filter(AlbumKey.id == key_id).first()
    if not album_key:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Album key not found")
    album, share = get_album_or_404(album_key.album_id, current_user, db)
    if album.owner_id != current_user.id:
        if not share or share.permission not in ["manage"]:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You don't have permission to manage keys")

    album_key.key = generate_random_key()
    db.commit()
    db.refresh(album_key)
    key_data = AlbumKeyRead.model_validate(album_key).model_dump()
    key_data["access_url"] = f"{FRONTEND_BASE_URL}/customer/gallery/{album_key.key}"
    return {
        "success": True,
        "data": key_data,
        "message": "Album key reset successfully",
    }


@router.post("/api/album-keys/{key_id}/enable", response_model=dict)
def enable_album_key(
    key_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    """启用相册密钥"""
    album_key = db.query(AlbumKey).filter(AlbumKey.id == key_id).first()
    if not album_key:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Album key not found")
    album, share = get_album_or_404(album_key.album_id, current_user, db)
    if album.owner_id != current_user.id:
        if not share or share.permission not in ["manage"]:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You don't have permission to manage keys")

    album_key.is_active = True
    db.commit()
    db.refresh(album_key)
    key_data = AlbumKeyRead.model_validate(album_key).model_dump()
    key_data["access_url"] = f"{FRONTEND_BASE_URL}/customer/gallery/{album_key.key}"
    return {
        "success": True,
        "data": key_data,
        "message": "Album key enabled successfully",
    }


# 选片记录相关路由
@router.get("/api/albums/{album_id}/selections", response_model=dict)
def get_album_selections(
    album_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    """获取相册的所有选片记录"""
    album, share = get_album_or_404(album_id, current_user, db)
    
    # 获取所有相关密钥
    album_keys = db.query(AlbumKey).filter(AlbumKey.album_id == album_id).all()
    key_ids = [key.id for key in album_keys]
    
    # 获取所有选片记录
    selections = db.query(Selection).filter(Selection.album_key_id.in_(key_ids)).all()
    
    # 为每条记录添加密钥信息
    selection_list = []
    for sel in selections:
        sel_data = SelectionRead.model_validate(sel).model_dump()
        # 找到对应的密钥
        for key in album_keys:
            if key.id == sel.album_key_id:
                sel_data["key"] = key.key
                break
        # 找到对应的照片信息
        photo = db.query(Photo).filter(Photo.id == sel.photo_id).first()
        if photo:
            sel_data["photo_filename"] = photo.filename
            sel_data["photo_id"] = photo.id
        
        selection_list.append(sel_data)
    
    return {
        "success": True,
        "data": selection_list,
        "message": "Selections fetched successfully",
    }


@router.get("/api/albums/{album_id}/selections/summary", response_model=dict)
def get_album_selections_summary(
    album_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    """获取相册选片统计摘要"""
    album, share = get_album_or_404(album_id, current_user, db)
    
    # 获取所有相关密钥
    album_keys = db.query(AlbumKey).filter(AlbumKey.album_id == album_id).all()
    key_ids = [key.id for key in album_keys]
    
    # 统计照片总数
    total_photos = db.query(Photo).filter(
        Photo.album_id == album_id,
        Photo.is_deleted == False
    ).count()
    
    # 获取所有选片记录
    selections = db.query(Selection).filter(Selection.album_key_id.in_(key_ids)).all()
    
    selected_photos = len(set(sel.photo_id for sel in selections))
    favorite_photos = sum(1 for sel in selections if sel.is_favorite)
    retouch_candidate_photos = sum(1 for sel in selections if sel.is_retouch_candidate)
    rejected_photos = sum(1 for sel in selections if sel.is_rejected)
    
    return {
        "success": True,
        "data": {
            "total_photos": total_photos,
            "selected_photos": selected_photos,
            "favorite_photos": favorite_photos,
            "retouch_candidate_photos": retouch_candidate_photos,
            "rejected_photos": rejected_photos,
            "total_selections": len(selections),
        },
        "message": "Selections summary fetched successfully",
    }


@router.post("/api/album-keys/validate", response_model=dict)
def validate_album_key(
    key: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    """验证相册密钥并保存到用户的访问记录"""
    album_key = db.query(AlbumKey).filter(AlbumKey.key == key, AlbumKey.is_active == True).first()
    
    if not album_key:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="无效的密钥或密钥已过期")
    
    album = db.query(Album).filter(Album.id == album_key.album_id).first()
    if not album:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="相册不存在")
    
    project = db.query(Project).filter(Project.id == album.project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="项目不存在")
    
    existing_share = db.query(Share).filter(
        Share.resource_type == "album",
        Share.resource_id == album.id,
        Share.shared_with_user_id == current_user.id,
    ).first()
    
    if not existing_share:
        share = Share(
            resource_type="album",
            resource_id=album.id,
            owner_id=project.owner_id,
            shared_with_user_id=current_user.id,
            permission="view"
        )
        db.add(share)
        db.commit()
        db.refresh(share)
    
    return {
        "success": True,
        "data": {
            "key": key,
            "album_id": album.id,
            "album_name": album.name,
            "project_id": project.id,
            "project_name": project.name,
            "resource_name": f"{project.name} - {album.name}",
        },
        "message": "密钥验证成功，相册已添加到'别人分享给我的'"
    }


@router.get("/api/album-keys/accessible-albums", response_model=dict)
def get_accessible_albums(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    """获取用户通过密钥访问过的相册列表"""
    accessible_albums = []
    
    shares = db.query(Share).filter(
        Share.resource_type == "album",
        Share.shared_with_user_id == current_user.id,
    ).all()
    
    for share in shares:
        album = db.query(Album).filter(Album.id == share.resource_id).first()
        if album:
            project = db.query(Project).filter(Project.id == album.project_id).first()
            if project:
                accessible_albums.append({
                    "id": f"key_access_{share.id}",
                    "resource_type": "album",
                    "resource_name": f"{project.name} - {album.name}",
                    "project_id": project.id,
                    "album_id": album.id,
                    "share_id": share.id,
                    "share_type": "key_access",
                    "permission": share.permission,
                })
    
    return {
        "success": True,
        "data": accessible_albums,
        "message": "Accessible albums fetched successfully"
    }
