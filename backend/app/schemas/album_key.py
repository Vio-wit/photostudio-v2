from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class AlbumKeyBase(BaseModel):
    allow_download: bool = Field(default=True)
    allow_selection: bool = Field(default=True)
    allow_comment: bool = Field(default=True)
    expires_at: datetime | None = None


class AlbumKeyCreate(AlbumKeyBase):
    pass


class AlbumKeyRead(AlbumKeyBase):
    id: int
    album_id: int
    created_by: int
    key: str
    is_active: bool
    access_url: str | None = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
