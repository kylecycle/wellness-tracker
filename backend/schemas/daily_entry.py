from datetime import date, datetime

from pydantic import BaseModel

from models.daily_entry import Mood, ActivityLevel, SleepQuality
from .medication_log import MedicationLogResponse
from .custom_item import CustomItemLogResponse


class DailyEntryCreate(BaseModel):
    date: date
    mood: Mood | None = None
    activity_level: ActivityLevel | None = None
    sleep_quality: SleepQuality | None = None
    journal: str | None = None


class DailyEntryUpdate(BaseModel):
    mood: Mood | None = None
    activity_level: ActivityLevel | None = None
    sleep_quality: SleepQuality | None = None
    journal: str | None = None


class DailyEntryResponse(BaseModel):
    id: int
    user_id: int
    date: date
    mood: Mood | None
    activity_level: ActivityLevel | None
    sleep_quality: SleepQuality | None
    journal: str | None
    medication_logs: list[MedicationLogResponse]
    custom_item_logs: list[CustomItemLogResponse]
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
