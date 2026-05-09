from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.models import Album, Project, Share, User
from app.schemas import ShareCreate, ShareRead
from app.services import get_current_user, get_db

router = APIRouter(prefix="/api/shares", tags=["shares"])


def get_resource_or_404(
    resource_type: str,
    resource_id: int,
    current_user: User,
    db: Session,
):
    if resource_type == "project":
        resource = db.query(Project).filter(Project.id == resource_id).first()
        if not resource:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
        if resource.owner_id != current_user.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only owner can share this resource")
        return resource
    elif resource_type == "album":
        album = db.query(Album).filter(Album.id == resource_id).first()
        if not album:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Album not found")
        if album.owner_id != current_user.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only owner can share this album")
        return album
    else:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid resource type")


@router.post("")
def create_share(
    payload: ShareCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    # Verify resource ownership
    get_resource_or_404(payload.resource_type, payload.resource_id, current_user, db)

    # Verify target user exists
    target_user = db.query(User).filter(User.username == payload.shared_with_username).first()
    if not target_user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User to share with not found")
    if target_user.id == current_user.id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot share with yourself")

    # Check existing share
    existing_share = db.query(Share).filter(
        Share.resource_type == payload.resource_type,
        Share.resource_id == payload.resource_id,
        Share.shared_with_user_id == target_user.id,
    ).first()

    if existing_share:
        existing_share.permission = payload.permission
        db.commit()
        db.refresh(existing_share)

        share_read = ShareRead.model_validate(existing_share).model_dump()
        share_read["shared_with_username"] = payload.shared_with_username
        return {
            "success": True,
            "data": share_read,
            "message": "Share permission updated successfully",
        }

    # Create new share
    share = Share(
        resource_type=payload.resource_type,
        resource_id=payload.resource_id,
        owner_id=current_user.id,
        shared_with_user_id=target_user.id,
        permission=payload.permission,
    )
    db.add(share)
    db.commit()
    db.refresh(share)

    share_read = ShareRead.model_validate(share).model_dump()
    share_read["shared_with_username"] = payload.shared_with_username
    return {
        "success": True,
        "data": share_read,
        "message": "Share created successfully",
    }


@router.get("/mine")
def list_my_shares(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    shares = db.query(Share, User.username).join(
        User, User.id == Share.shared_with_user_id
    ).filter(
        Share.owner_id == current_user.id
    ).all()

    result = []
    for share, username in shares:
        sr = ShareRead.model_validate(share).model_dump()
        sr["shared_with_username"] = username
        
        if share.resource_type == "project":
            project = db.query(Project).filter(Project.id == share.resource_id).first()
            if project:
                sr["resource_name"] = project.name
        elif share.resource_type == "album":
            album = db.query(Album).filter(Album.id == share.resource_id).first()
            if album:
                project = db.query(Project).filter(Project.id == album.project_id).first()
                sr["resource_name"] = f"{project.name if project else ''} - {album.name}"
                sr["project_id"] = album.project_id
        
        result.append(sr)

    return {"success": True, "data": result, "message": "Shares fetched successfully"}


@router.get("/received")
def list_received_shares(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    shares = db.query(Share, User.username).join(
        User, User.id == Share.owner_id
    ).filter(
        Share.shared_with_user_id == current_user.id
    ).all()

    result = []
    for share, owner_username in shares:
        sr = ShareRead.model_validate(share).model_dump()
        sr["shared_with_username"] = current_user.username
        sr["owner_name"] = owner_username
        
        if share.resource_type == "project":
            project = db.query(Project).filter(Project.id == share.resource_id).first()
            if project:
                sr["resource_name"] = project.name
        elif share.resource_type == "album":
            album = db.query(Album).filter(Album.id == share.resource_id).first()
            if album:
                project = db.query(Project).filter(Project.id == album.project_id).first()
                sr["resource_name"] = f"{project.name if project else ''} - {album.name}"
                sr["project_id"] = album.project_id
        
        result.append(sr)

    return {"success": True, "data": result, "message": "Received shares fetched successfully"}


@router.delete("/{share_id}")
def delete_share(
    share_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    share = db.query(Share).filter(Share.id == share_id).first()
    if not share:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Share not found")

    if share.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only owner can delete this share",
        )

    db.delete(share)
    db.commit()

    return {"success": True, "data": None, "message": "Share deleted successfully"}
