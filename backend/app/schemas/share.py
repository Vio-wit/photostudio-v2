from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class ShareBase(BaseModel):
    resource_type: str = Field(min_length=1, max_length=32)
    resource_id: int
    shared_with_username: str | None = Field(default=None, min_length=3, max_length=64)
    permission: str = Field(default="view", min_length=1, max_length=32)


class ShareCreate(ShareBase):
    pass


class ShareRead(ShareBase):
    id: int
    owner_id: int
    shared_with_user_id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)