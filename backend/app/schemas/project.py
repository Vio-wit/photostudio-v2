from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class ProjectBase(BaseModel):
    name: str = Field(min_length=1, max_length=128)
    description: str | None = Field(default=None, max_length=1024)


class ProjectCreate(ProjectBase):
    pass


class ProjectUpdate(ProjectBase):
    status: str | None = Field(default=None, max_length=32)


class ProjectRead(ProjectBase):
    id: int
    owner_id: int
    status: str
    access_type: str | None = "owner"
    permission: str | None = "manage"
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
