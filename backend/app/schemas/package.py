from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class PackageBase(BaseModel):
    name: str = Field(min_length=1, max_length=128)
    description: str | None = None
    price: float = Field(ge=0)
    duration: int | None = None  # in minutes
    photo_count: int | None = None
    is_active: bool = True


class PackageCreate(PackageBase):
    pass


class PackageUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    price: float | None = None
    duration: int | None = None
    photo_count: int | None = None
    is_active: bool | None = None


class PackageRead(PackageBase):
    id: int
    owner_id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
