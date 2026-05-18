from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.models import Booking, Package, User
from app.schemas import BookingCreate, BookingUpdate, BookingRead
from app.services import get_current_user, get_db

router = APIRouter(tags=["bookings"])


def enrich_booking_data(booking: Booking, db: Session) -> dict:
    data = BookingRead.model_validate(booking).model_dump()

    if booking.customer_name:
        data["customer_name"] = booking.customer_name
    elif booking.customer_id:
        customer = db.query(User).filter(User.id == booking.customer_id).first()
        if customer:
            data["customer_name"] = customer.username

    if booking.photographer_name:
        data["photographer_name"] = booking.photographer_name
    elif booking.photographer_id:
        photographer = db.query(User).filter(User.id == booking.photographer_id).first()
        if photographer:
            data["photographer_name"] = photographer.username

    if booking.package_id:
        package = db.query(Package).filter(Package.id == booking.package_id).first()
        if package:
            data["package_name"] = package.name

    return data


def get_booking_or_404(booking_id: int, current_user: User, db: Session) -> Booking:
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if not booking:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")
    
    # 管理员和拥有者可以访问所有预约
    if current_user.role in ["admin", "owner"]:
        return booking
    
    # 摄影师可以访问分配给自己的预约
    if booking.photographer_id == current_user.id:
        return booking
    
    # 客户可以访问自己创建的预约（通过客户ID或客户名称匹配）
    if booking.customer_id == current_user.id:
        return booking
    
    raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")


@router.get("/api/bookings", response_model=dict)
def list_bookings(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.role in ["admin", "owner"]:
        bookings = db.query(Booking).all()
    elif current_user.role == "photographer":
        bookings = db.query(Booking).filter(
            (Booking.customer_id == current_user.id) | (Booking.photographer_id == current_user.id)
        ).all()
    else:
        bookings = db.query(Booking).filter(Booking.customer_id == current_user.id).all()
    
    result = []
    for bk in bookings:
        result.append(enrich_booking_data(bk, db))
    
    return {
        "success": True,
        "data": result,
        "message": "Bookings fetched successfully"
    }


@router.get("/api/bookings/my", response_model=dict)
def list_my_bookings(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    bookings = db.query(Booking).filter(Booking.customer_id == current_user.id).all()
    
    result = []
    for bk in bookings:
        result.append(enrich_booking_data(bk, db))
    
    return {
        "success": True,
        "data": result,
        "message": "My bookings fetched successfully"
    }


@router.get("/api/bookings/{booking_id}", response_model=dict)
def get_booking(booking_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    booking = get_booking_or_404(booking_id, current_user, db)
    data = enrich_booking_data(booking, db)

    return {
        "success": True,
        "data": data,
        "message": "Booking fetched successfully"
    }


@router.post("/api/bookings", response_model=dict)
def create_booking(payload: BookingCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    customer_id = current_user.id
    
    if payload.customer_name and current_user.role in ["admin", "owner"]:
        customer_id = None
    
    photographer_id = payload.photographer_id
    photographer_name = payload.photographer_name
    
    if photographer_id == 'custom':
        photographer_id = None
    
    booking = Booking(
        customer_id=customer_id,
        customer_name=payload.customer_name,
        package_id=payload.package_id,
        photographer_id=photographer_id,
        photographer_name=photographer_name,
        booking_time=payload.booking_time,
        duration=payload.duration,
        status="pending",
        shoot_type=payload.shoot_type,
        notes=payload.notes,
        total_amount=payload.total_amount
    )
    db.add(booking)
    db.commit()
    db.refresh(booking)
    
    return {
        "success": True,
        "data": BookingRead.model_validate(booking).model_dump(),
        "message": "Booking created successfully"
    }


@router.put("/api/bookings/{booking_id}", response_model=dict)
def update_booking(booking_id: int, payload: BookingUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    booking = get_booking_or_404(booking_id, current_user, db)
    
    # 只有客户可以修改待处理的预约
    if booking.customer_id != current_user.id or booking.status != "pending":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Cannot modify this booking")
    
    if payload.package_id is not None:
        booking.package_id = payload.package_id
    if payload.photographer_id is not None:
        booking.photographer_id = payload.photographer_id
    if payload.booking_time is not None:
        booking.booking_time = payload.booking_time
    if payload.duration is not None:
        booking.duration = payload.duration
    if payload.shoot_type is not None:
        booking.shoot_type = payload.shoot_type
    if payload.notes is not None:
        booking.notes = payload.notes
    if payload.total_amount is not None:
        booking.total_amount = payload.total_amount
    
    db.commit()
    db.refresh(booking)
    
    return {
        "success": True,
        "data": BookingRead.model_validate(booking).model_dump(),
        "message": "Booking updated successfully"
    }


@router.post("/api/bookings/{booking_id}/approve", response_model=dict)
def approve_booking(booking_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    booking = get_booking_or_404(booking_id, current_user, db)
    
    # 只有摄影师或管理员可以批准
    if (
        booking.photographer_id != current_user.id
        and current_user.role not in ["admin", "owner"]
    ):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Cannot approve this booking")
    
    booking.status = "approved"
    db.commit()
    db.refresh(booking)
    
    return {
        "success": True,
        "data": BookingRead.model_validate(booking).model_dump(),
        "message": "Booking approved successfully"
    }


@router.post("/api/bookings/{booking_id}/reject", response_model=dict)
def reject_booking(booking_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    booking = get_booking_or_404(booking_id, current_user, db)
    
    # 只有摄影师或管理员可以拒绝
    if (
        booking.photographer_id != current_user.id
        and current_user.role not in ["admin", "owner"]
    ):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Cannot reject this booking")
    
    booking.status = "rejected"
    db.commit()
    db.refresh(booking)
    
    return {
        "success": True,
        "data": BookingRead.model_validate(booking).model_dump(),
        "message": "Booking rejected successfully"
    }


@router.post("/api/bookings/{booking_id}/complete", response_model=dict)
def complete_booking(booking_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    booking = get_booking_or_404(booking_id, current_user, db)
    
    # 只有摄影师、拥有者或管理员可以标记完成
    if (
        booking.photographer_id != current_user.id
        and current_user.role not in ["admin", "owner"]
    ):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Cannot complete this booking")
    
    booking.status = "completed"
    db.commit()
    db.refresh(booking)
    
    return {
        "success": True,
        "data": BookingRead.model_validate(booking).model_dump(),
        "message": "Booking completed successfully"
    }


@router.post("/api/bookings/{booking_id}/cancel", response_model=dict)
def cancel_booking(booking_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    booking = get_booking_or_404(booking_id, current_user, db)
    
    # 客户可以取消自己的预约，管理员或摄影师也可以
    if (
        booking.customer_id != current_user.id
        and booking.photographer_id != current_user.id
        and current_user.role not in ["admin", "owner"]
    ):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Cannot cancel this booking")
    
    booking.status = "cancelled"
    db.commit()
    db.refresh(booking)
    
    return {
        "success": True,
        "data": BookingRead.model_validate(booking).model_dump(),
        "message": "Booking cancelled successfully"
    }
