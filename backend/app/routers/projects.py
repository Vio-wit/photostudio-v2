from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.models import Album, Booking, Photo, Project, Share, User
from app.schemas import ProjectCreate, ProjectRead, ProjectUpdate
from app.services import get_current_user, get_db

router = APIRouter(prefix="/api/projects", tags=["projects"])


def get_project_or_404(
    project_id: int,
    db: Session,
    current_user: User,
) -> tuple[Project, Share | None]:
    """Get project with permission check"""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")

    share = None
    if project.owner_id != current_user.id:
        share = db.query(Share).filter(
            Share.resource_type == "project",
            Share.resource_id == project_id,
            Share.shared_with_user_id == current_user.id,
        ).first()
        if not share:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access to this project is forbidden")

    return project, share


@router.get("")
def list_projects(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    own_projects = db.query(Project).filter(Project.owner_id == current_user.id).all()
    shared_projects_query = db.query(Project, Share).join(
        Share,
        (Share.resource_type == "project") &
        (Share.resource_id == Project.id) &
        (Share.shared_with_user_id == current_user.id),
    ).all()

    result = []

    for p in own_projects:
        pr = ProjectRead.model_validate(p).model_dump()
        pr["access_type"] = "owner"
        pr["permission"] = "manage"
        pr["photo_count"] = db.query(Photo).filter(Photo.project_id == p.id, Photo.is_deleted == False).count()
        pr["album_count"] = db.query(Album).filter(Album.project_id == p.id).count()
        result.append(pr)

    for p, share in shared_projects_query:
        pr = ProjectRead.model_validate(p).model_dump()
        pr["access_type"] = "shared"
        pr["permission"] = share.permission
        pr["photo_count"] = db.query(Photo).filter(Photo.project_id == p.id, Photo.is_deleted == False).count()
        pr["album_count"] = db.query(Album).filter(Album.project_id == p.id).count()
        result.append(pr)

    return {
        "success": True,
        "data": result,
        "message": "Projects fetched successfully",
    }


@router.get("/stats")
def get_project_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    own_project_ids = [p.id for p in db.query(Project).filter(Project.owner_id == current_user.id).all()]
    
    shared_projects_query = db.query(Share).filter(
        Share.resource_type == "project",
        Share.shared_with_user_id == current_user.id,
    ).all()
    shared_project_ids = [s.resource_id for s in shared_projects_query]
    
    all_project_ids = own_project_ids + shared_project_ids

    photo_count = db.query(Photo).filter(
        Photo.project_id.in_(all_project_ids),
        Photo.is_deleted == False,
    ).count()

    album_count = db.query(Album).filter(
        Album.project_id.in_(all_project_ids),
    ).count()

    booking_count = db.query(Booking).filter(
        Booking.customer_id == current_user.id,
        Booking.status == "pending",
    ).count()

    project_count = len(all_project_ids)

    return {
        "success": True,
        "data": {
            "projects": project_count,
            "photos": photo_count,
            "albums": album_count,
            "bookings": booking_count,
        },
        "message": "Stats fetched successfully",
    }


@router.get("/{project_id}")
def get_project(
    project_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    project, share = get_project_or_404(project_id, db, current_user)

    pr = ProjectRead.model_validate(project).model_dump()
    if share:
        pr["access_type"] = "shared"
        pr["permission"] = share.permission

    return {
        "success": True,
        "data": pr,
        "message": "Project fetched successfully",
    }


@router.post("")
def create_project(
    payload: ProjectCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    project = Project(
        name=payload.name,
        description=payload.description,
        owner_id=current_user.id,
        status="active",
    )
    db.add(project)
    db.commit()
    db.refresh(project)

    return {
        "success": True,
        "data": ProjectRead.model_validate(project).model_dump(),
        "message": "Project created successfully",
    }


@router.put("/{project_id}")
def update_project(
    project_id: int,
    payload: ProjectUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    project, share = get_project_or_404(project_id, db, current_user)

    if project.owner_id != current_user.id:
        if not share or share.permission not in ["manage"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You don't have permission to edit this project",
            )

    if payload.name is not None:
        project.name = payload.name
    if payload.description is not None:
        project.description = payload.description
    if payload.status is not None:
        project.status = payload.status

    db.commit()
    db.refresh(project)

    return {
        "success": True,
        "data": ProjectRead.model_validate(project).model_dump(),
        "message": "Project updated successfully",
    }


@router.delete("/{project_id}")
def delete_project(
    project_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    project, share = get_project_or_404(project_id, db, current_user)
    if project.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only owner can delete this project",
        )

    db.delete(project)
    db.commit()

    return {"success": True, "data": None, "message": "Project deleted successfully"}
