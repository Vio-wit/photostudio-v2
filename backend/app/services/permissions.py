from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models import Album, Photo, Project, Share, User

PERMISSION_LEVELS = {
    "view": 1,
    "select": 2,
    "upload": 3,
    "manage": 4,
}


def permission_allows(current_permission: str | None, required_permission: str) -> bool:
    return PERMISSION_LEVELS.get(current_permission or "", 0) >= PERMISSION_LEVELS.get(required_permission, 0)


def _owner_access() -> dict:
    return {"access_type": "owner", "permission": "manage", "share": None}


def get_project_access(project_id: int, current_user: User, db: Session) -> tuple[Project, dict]:
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")

    if project.owner_id == current_user.id:
        return project, _owner_access()

    share = db.query(Share).filter(
        Share.resource_type == "project",
        Share.resource_id == project_id,
        Share.shared_with_user_id == current_user.id,
    ).first()
    if not share:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access to this project is forbidden")

    return project, {"access_type": "shared", "permission": share.permission, "share": share}


def get_album_access(album_id: int, current_user: User, db: Session) -> tuple[Album, dict]:
    album = db.query(Album).filter(Album.id == album_id).first()
    if not album:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Album not found")

    if album.owner_id == current_user.id:
        return album, _owner_access()

    album_share = db.query(Share).filter(
        Share.resource_type == "album",
        Share.resource_id == album_id,
        Share.shared_with_user_id == current_user.id,
    ).first()
    project, project_access = get_project_access(album.project_id, current_user, db)

    if album_share and permission_allows(album_share.permission, project_access["permission"]):
        return album, {"access_type": "shared", "permission": album_share.permission, "share": album_share, "project": project}

    return album, {**project_access, "project": project}


def ensure_project_access(project_id: int, current_user: User, db: Session, required_permission: str = "view") -> tuple[Project, dict]:
    project, access = get_project_access(project_id, current_user, db)
    if access["access_type"] != "owner" and not permission_allows(access["permission"], required_permission):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"You don't have permission to {required_permission} this project",
        )
    return project, access


def ensure_album_access(album_id: int, current_user: User, db: Session, required_permission: str = "view") -> tuple[Album, dict]:
    album, access = get_album_access(album_id, current_user, db)
    if access["access_type"] != "owner" and not permission_allows(access["permission"], required_permission):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"You don't have permission to {required_permission} this album",
        )
    return album, access


def get_photo_access(photo_id: int, current_user: User, db: Session) -> tuple[Photo, dict]:
    photo = db.query(Photo).filter(Photo.id == photo_id, Photo.is_deleted == False).first()
    if not photo:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Photo not found")

    if photo.owner_id == current_user.id:
        return photo, _owner_access()

    album_access = None
    if photo.album_id is not None:
        try:
            _, album_access = get_album_access(photo.album_id, current_user, db)
        except HTTPException:
            album_access = None

    if album_access is not None:
        return photo, album_access

    _, project_access = get_project_access(photo.project_id, current_user, db)
    return photo, project_access
