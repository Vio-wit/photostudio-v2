from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.models import Booking, User
from app.schemas import BookingCreate, BookingUpdate, BookingRead
from app.services import get_current_user, get_db

router = APIRouter(tags=["bookings"])


def get_booking_or_404(booking_id: int, current_user: User, db: Session) -> Booking:
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if not booking:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")
    
    # 只有客户、摄影师或管理员可以访问
    if (
        booking.customer_id != current_user.id
        and booking.photographer_id != current_user.id
        and current_user.role != "admin"
    ):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
    
    return booking


@router.get("/api/bookings", response_model=dict)
def list_bookings(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.role == "admin":
        bookings = db.query(Booking).all()
    elif current_user.role in ["owner", "photographer"]:
        # 作为摄影师或拥有者，可以看到分配给自己的和自己创建的
        bookings = db.query(Booking).filter(
            (Booking.customer_id == current_user.id) | (Booking.photographer_id == current_user.id)
        ).all()
    else:
        # 普通客户只能看到自己的预约
        bookings = db.query(Booking).filter(Booking.customer_id == current_user.id).all()
    
    return {
        "success": True,
        "data": [BookingRead.model_validate(bk).model_dump() for bk in bookings],
        "message": "Bookings fetched successfully"
    }


@router.get("/api/bookings/my", response_model=dict)
def list_my_bookings(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    bookings = db.query(Booking).filter(Booking.customer_id == current_user.id).all()
    return {
        "success": True,
        "data": [BookingRead.model_validate(bk).model_dump() for bk in bookings],
        "message": "My bookings fetched successfully"
    }


@router.get("/api/bookings/{booking_id}", response_model=dict)
def get_booking(booking_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    booking = get_booking_or_404(booking_id, current_user, db)
    return {
        "success": True,
        "data": BookingRead.model_validate(booking).model_dump(),
        "message": "Booking fetched successfully"
    }


@router.post("/api/bookings", response_model=dict)
def create_booking(payload: BookingCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    booking = Booking(
        customer_id=current_user.id,
        package_id=payload.package_id,
        photographer_id=payload.photographer_id,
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
