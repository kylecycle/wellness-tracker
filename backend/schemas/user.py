from datetime import datetime

from pydantic import BaseModel, Field


class UserCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    family_id: int | None = None  # if None, create/use default family


class UserUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=255)


class UserResponse(BaseModel):
    id: int
    family_id: int
    name: str
    created_at: datetime

    model_config = {"from_attributes": True}
