from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class PhotoBase(BaseModel):
    filename: str = Field(min_length=1, max_length=255)
    file_ext: str = Field(min_length=1, max_length=16)
    file_size: int = Field(ge=0)


class PhotoCreate(PhotoBase):
    project_id: int
    album_id: int | None = None
    original_path: str = Field(min_length=1, max_length=512)
    thumbnail_path: str | None = Field(default=None, max_length=512)
    width: int | None = None
    height: int | None = None


class PhotoUpdate(BaseModel):
    album_id: int | None = None
    is_deleted: bool | None = None


class PhotoBatchMove(BaseModel):
    photo_ids: list[int]
    album_id: int | None = None


class PhotoBatchDelete(BaseModel):
    photo_ids: list[int]


class PhotoRead(PhotoBase):
    id: int
    project_id: int
    album_id: int | None = None
    owner_id: int
    original_path: str
    thumbnail_path: str | None = None
    width: int | None = None
    height: int | None = None
    is_deleted: bool
    blur_score: float | None = None
    is_blurry: bool | None = None
    brightness_score: float | None = None
    brightness_level: str | None = None
    has_face: bool | None = None
    face_count: int | None = None
    content_category: str | None = None
    content_confidence: float | None = None
    analysis_status: str
    original_url: str | None = None
    thumbnail_url: str | None = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
