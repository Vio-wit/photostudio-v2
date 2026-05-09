from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.models import User
from app.schemas import UserCreate, UserRead, UserUpdate
from app.services import get_current_user, get_db
from app.utils import get_password_hash

router = APIRouter(prefix="/api/users", tags=["users"])


def require_admin(current_user: User) -> None:
    if current_user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin permission required")


def get_user_or_404(user_id: int, db: Session) -> User:
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user


@router.get("")
def list_users(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    require_admin(current_user)
    users = db.query(User).order_by(User.created_at.desc()).all()
    return {
        "success": True,
        "data": [UserRead.model_validate(user).model_dump() for user in users],
        "message": "Users fetched successfully",
    }


@router.get("/photographers")
def list_photographers(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    users = db.query(User).filter(User.role.in_(["photographer", "owner"]), User.is_active == True).all()
    return {
        "success": True,
        "data": [UserRead.model_validate(user).model_dump() for user in users],
        "message": "Photographers fetched successfully",
    }


@router.get("/{user_id}")
def get_user(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    if current_user.role != "admin" and current_user.id != user_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
    user = get_user_or_404(user_id, db)
    return {
        "success": True,
        "data": UserRead.model_validate(user).model_dump(),
        "message": "User fetched successfully",
    }


@router.post("")
def create_user(
    payload: UserCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    require_admin(current_user)

    exists = db.query(User).filter(User.username == payload.username).first()
    if exists:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username already exists")

    user = User(
        username=payload.username,
        email=payload.email,
        phone=payload.phone,
        role=payload.role,
        is_active=True,
        password_hash=get_password_hash(payload.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return {
        "success": True,
        "data": UserRead.model_validate(user).model_dump(),
        "message": "User created successfully",
    }


@router.put("/{user_id}")
def update_user(
    user_id: int,
    payload: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    if current_user.role != "admin" and current_user.id != user_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")

    user = get_user_or_404(user_id, db)

    if payload.username is not None:
        user.username = payload.username
    if payload.email is not None:
        user.email = payload.email
    if payload.phone is not None:
        user.phone = payload.phone
    if payload.password is not None:
        user.password_hash = get_password_hash(payload.password)
    if payload.role is not None:
        require_admin(current_user)
        user.role = payload.role
    if payload.is_active is not None:
        require_admin(current_user)
        user.is_active = payload.is_active

    db.commit()
    db.refresh(user)
    return {
        "success": True,
        "data": UserRead.model_validate(user).model_dump(),
        "message": "User updated successfully",
    }


@router.delete("/{user_id}")
def delete_user(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    require_admin(current_user)
    if current_user.id == user_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot delete current user")
    user = get_user_or_404(user_id, db)
    db.delete(user)
    db.commit()
    return {"success": True, "data": None, "message": "User deleted successfully"}
