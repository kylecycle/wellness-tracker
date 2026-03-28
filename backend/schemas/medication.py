from datetime import datetime

from pydantic import BaseModel, Field


class MedicationCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)


class MedicationUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=255)
    is_active: bool | None = None


class MedicationResponse(BaseModel):
    id: int
    user_id: int
    name: str
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}
