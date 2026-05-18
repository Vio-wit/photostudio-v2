from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class AlbumBase(BaseModel):
    name: str = Field(min_length=1, max_length=128)
    type: str = Field(default="custom", max_length=32)
    allow_download: bool = Field(default=True)


class AlbumCreate(AlbumBase):
    project_id: int | None = None


class AlbumUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=128)
    type: str | None = Field(default=None, max_length=32)
    allow_download: bool | None = None


class AlbumRead(AlbumBase):
    id: int
    project_id: int
    owner_id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
