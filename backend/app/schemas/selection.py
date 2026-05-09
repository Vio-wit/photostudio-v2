from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class SelectionBase(BaseModel):
    photo_id: int
    visitor_name: str | None = Field(default=None, max_length=255)
    is_favorite: bool = False
    is_retouch_candidate: bool = False
    is_rejected: bool = False
    comment: str | None = None


class SelectionCreate(SelectionBase):
    album_key_id: int


class SelectionUpdate(BaseModel):
    visitor_name: str | None = Field(default=None, max_length=255)
    is_favorite: bool | None = None
    is_retouch_candidate: bool | None = None
    is_rejected: bool | None = None
    comment: str | None = None


class SelectionRead(SelectionBase):
    id: int
    album_key_id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class PublicSelectionCreate(BaseModel):
    key: str
    visitor_name: str | None = Field(default=None, max_length=255)
    is_favorite: bool = False
    is_retouch_candidate: bool = False
    is_rejected: bool = False
    comment: str | None = None
