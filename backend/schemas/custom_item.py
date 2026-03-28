from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field, model_validator


class CustomItemDefinitionCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)


class CustomItemDefinitionUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=255)
    is_active: bool | None = None


class CustomItemDefinitionResponse(BaseModel):
    id: int
    user_id: int
    name: str
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class CustomItemLogCreate(BaseModel):
    custom_item_definition_id: int
    completed: bool = False


class CustomItemLogUpdate(BaseModel):
    completed: bool


class CustomItemLogResponse(BaseModel):
    id: int
    daily_entry_id: int
    custom_item_definition_id: int
    custom_item_name: str
    completed: bool
    created_at: datetime

    model_config = {"from_attributes": True}

    @model_validator(mode="before")
    @classmethod
    def populate_custom_item_name(cls, data: Any) -> Any:
        if hasattr(data, "definition") and data.definition is not None:
            return {
                "id": data.id,
                "daily_entry_id": data.daily_entry_id,
                "custom_item_definition_id": data.custom_item_definition_id,
                "custom_item_name": data.definition.name,
                "completed": data.completed,
                "created_at": data.created_at,
            }
        return data
