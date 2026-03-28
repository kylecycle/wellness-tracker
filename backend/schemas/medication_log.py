from datetime import datetime
from typing import Any

from pydantic import BaseModel, model_validator


class MedicationLogUpdate(BaseModel):
    taken: bool


class MedicationLogResponse(BaseModel):
    id: int
    daily_entry_id: int
    medication_id: int
    medication_name: str
    taken: bool
    created_at: datetime

    model_config = {"from_attributes": True}

    @model_validator(mode="before")
    @classmethod
    def populate_medication_name(cls, data: Any) -> Any:
        if hasattr(data, "medication") and data.medication is not None:
            return {
                "id": data.id,
                "daily_entry_id": data.daily_entry_id,
                "medication_id": data.medication_id,
                "medication_name": data.medication.name,
                "taken": data.taken,
                "created_at": data.created_at,
            }
        return data
