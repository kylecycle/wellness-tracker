from pydantic import BaseModel, Field


class ConfigMedication(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    is_active: bool = True


class ConfigCustomItem(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    is_active: bool = True


class ConfigUser(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    medications: list[ConfigMedication] = []
    custom_items: list[ConfigCustomItem] = []


class ConfigFamily(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    users: list[ConfigUser] = []


class ConfigImport(BaseModel):
    families: list[ConfigFamily] = []
