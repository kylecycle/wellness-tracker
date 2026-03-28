from datetime import date

from pydantic import BaseModel

from models.daily_entry import Mood, ActivityLevel, SleepQuality
from .medication_log import MedicationLogResponse
from .custom_item import CustomItemLogResponse


class DailyHistoryItem(BaseModel):
    date: date
    mood: Mood | None
    activity_level: ActivityLevel | None
    sleep_quality: SleepQuality | None
    journal: str | None
    medication_logs: list[MedicationLogResponse]
    custom_item_logs: list[CustomItemLogResponse]


class WeeklyHistoryItem(BaseModel):
    week_start: date  # Monday of the week
    avg_mood: float | None  # 1.0–5.0, None if no data
    avg_activity: float | None
    avg_sleep: float | None


class MonthlyHistoryItem(BaseModel):
    week_number: int  # ISO week number
    week_start: date
    avg_mood: float | None
    avg_activity: float | None
    avg_sleep: float | None
