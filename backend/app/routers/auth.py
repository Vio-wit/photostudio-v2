from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.models import User
from app.schemas import TokenPayload, UserCreate, UserLogin, UserRead
from app.services import get_current_user, get_db
from app.utils import create_access_token, get_password_hash, verify_password

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/register")
def register(payload: UserCreate, db: Session = Depends(get_db)) -> dict:
    exists = db.query(User).filter(User.username == payload.username).first()
    if exists:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username already exists")

    user = User(
        username=payload.username,
        email=payload.email,
        phone=payload.phone,
        role=payload.role,
        password_hash=get_password_hash(payload.password),
        is_active=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    return {"success": True, "data": UserRead.model_validate(user).model_dump(), "message": "Registered successfully"}


@router.post("/login")
def login(payload: UserLogin, db: Session = Depends(get_db)) -> dict:
    user = db.query(User).filter(User.username == payload.username).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid username or password")

    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="User is disabled")

    token = create_access_token(user.username)
    token_payload = TokenPayload(access_token=token, user=UserRead.model_validate(user))
    return {"success": True, "data": token_payload.model_dump(), "message": "Login successful"}


@router.get("/me")
def me(current_user: User = Depends(get_current_user)) -> dict:
    return {
        "success": True,
        "data": UserRead.model_validate(current_user).model_dump(),
        "message": "User profile fetched",
    }
