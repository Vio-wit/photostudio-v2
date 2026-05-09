from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.models import Package, User
from app.schemas import PackageCreate, PackageUpdate, PackageRead
from app.services import get_current_user, get_db

router = APIRouter(tags=["packages"])


def get_package_or_404(package_id: int, current_user: User, db: Session) -> Package:
    package = db.query(Package).filter(Package.id == package_id).first()
    if not package:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Package not found")
    
    # 只有所有者可以修改/删除，或者管理员可以访问所有
    if package.owner_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
    
    return package


@router.get("/api/packages", response_model=dict)
def list_packages(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.role == "admin":
        packages = db.query(Package).all()
    else:
        packages = db.query(Package).filter(
            (Package.owner_id == current_user.id) | (Package.is_active == True)
        ).all()
    
    return {
        "success": True,
        "data": [PackageRead.model_validate(pkg).model_dump() for pkg in packages],
        "message": "Packages fetched successfully"
    }


@router.get("/api/packages/{package_id}", response_model=dict)
def get_package(package_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    package = db.query(Package).filter(Package.id == package_id).first()
    if not package:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Package not found")
    
    if not package.is_active and package.owner_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
    
    return {
        "success": True,
        "data": PackageRead.model_validate(package).model_dump(),
        "message": "Package fetched successfully"
    }


@router.post("/api/packages", response_model=dict)
def create_package(payload: PackageCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    package = Package(
        name=payload.name,
        description=payload.description,
        price=payload.price,
        duration=payload.duration,
        photo_count=payload.photo_count,
        is_active=payload.is_active,
        owner_id=current_user.id
    )
    db.add(package)
    db.commit()
    db.refresh(package)
    
    return {
        "success": True,
        "data": PackageRead.model_validate(package).model_dump(),
        "message": "Package created successfully"
    }


@router.put("/api/packages/{package_id}", response_model=dict)
def update_package(package_id: int, payload: PackageUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    package = get_package_or_404(package_id, current_user, db)
    
    if payload.name is not None:
        package.name = payload.name
    if payload.description is not None:
        package.description = payload.description
    if payload.price is not None:
        package.price = payload.price
    if payload.duration is not None:
        package.duration = payload.duration
    if payload.photo_count is not None:
        package.photo_count = payload.photo_count
    if payload.is_active is not None:
        package.is_active = payload.is_active
    
    db.commit()
    db.refresh(package)
    
    return {
        "success": True,
        "data": PackageRead.model_validate(package).model_dump(),
        "message": "Package updated successfully"
    }


@router.delete("/api/packages/{package_id}", response_model=dict)
def delete_package(package_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    package = get_package_or_404(package_id, current_user, db)
    
    db.delete(package)
    db.commit()
    
    return {
        "success": True,
        "data": None,
        "message": "Package deleted successfully"
    }
