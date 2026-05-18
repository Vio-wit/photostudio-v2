from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class BookingBase(BaseModel):
    package_id: int | None = None
    photographer_id: int | None = None
    photographer_name: str | None = None
    booking_time: datetime | None = None
    duration: int | None = None  # in minutes
    shoot_type: str | None = None
    notes: str | None = None
    total_amount: float | None = None
    customer_name: str | None = None


class BookingCreate(BookingBase):
    pass


class BookingUpdate(BaseModel):
    package_id: int | None = None
    photographer_id: int | None = None
    photographer_name: str | None = None
    booking_time: datetime | None = None
    duration: int | None = None
    shoot_type: str | None = None
    notes: str | None = None
    total_amount: float | None = None
    customer_name: str | None = None


class BookingRead(BookingBase):
    id: int
    customer_id: int | None = None
    status: str  # pending, approved, rejected, completed, cancelled
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
