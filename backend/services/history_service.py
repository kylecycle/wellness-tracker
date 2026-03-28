from datetime import date, timedelta

from sqlalchemy.orm import Session

from models.daily_entry import Mood, ActivityLevel, SleepQuality
from repositories import DailyEntryRepository, UserRepository
from schemas import DailyHistoryItem, WeeklyHistoryItem, MonthlyHistoryItem
from schemas.medication_log import MedicationLogResponse
from schemas.custom_item import CustomItemLogResponse

# Enum to integer mapping for averaging
MOOD_TO_INT: dict[str, int] = {
    Mood.VERY_SICK.value: 1,
    Mood.SICK.value: 2,
    Mood.NEUTRAL.value: 3,
    Mood.HAPPY.value: 4,
    Mood.VERY_HAPPY.value: 5,
}

ACTIVITY_TO_INT: dict[str, int] = {
    ActivityLevel.VERY_LAZY.value: 1,
    ActivityLevel.LAZY.value: 2,
    ActivityLevel.NORMAL.value: 3,
    ActivityLevel.ACTIVE.value: 4,
    ActivityLevel.VERY_ACTIVE.value: 5,
}

SLEEP_TO_INT: dict[str, int] = {
    SleepQuality.VERY_POOR.value: 1,
    SleepQuality.POOR.value: 2,
    SleepQuality.FAIR.value: 3,
    SleepQuality.GOOD.value: 4,
    SleepQuality.EXCELLENT.value: 5,
}


def _avg(values: list[int]) -> float | None:
    if not values:
        return None
    return round(sum(values) / len(values), 2)


class HistoryService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.entry_repo = DailyEntryRepository(db)
        self.user_repo = UserRepository(db)

    def _require_user(self, user_id: int) -> None:
        if self.user_repo.get(user_id) is None:
            raise ValueError(f"User {user_id} not found")

    def get_daily(self, user_id: int, start: date, end: date) -> list[DailyHistoryItem]:
        self._require_user(user_id)
        entries = self.entry_repo.list_range(user_id, start, end)
        return [
            DailyHistoryItem(
                date=e.date,
                mood=Mood(e.mood) if e.mood else None,
                activity_level=ActivityLevel(e.activity_level) if e.activity_level else None,
                sleep_quality=SleepQuality(e.sleep_quality) if e.sleep_quality else None,
                journal=e.journal,
                medication_logs=[MedicationLogResponse.model_validate(ml) for ml in e.medication_logs],
                custom_item_logs=[CustomItemLogResponse.model_validate(cl) for cl in e.custom_item_logs],
            )
            for e in entries
        ]

    def get_weekly(self, user_id: int, start: date, end: date) -> list[WeeklyHistoryItem]:
        """Return average mood/activity grouped by ISO week (Mon–Sun) within range."""
        self._require_user(user_id)
        entries = self.entry_repo.list_range(user_id, start, end)

        # Group entries by week start (Monday)
        weeks: dict[date, list] = {}
        for e in entries:
            week_start = e.date - timedelta(days=e.date.weekday())
            weeks.setdefault(week_start, []).append(e)

        result = []
        for week_start in sorted(weeks):
            week_entries = weeks[week_start]
            moods = [MOOD_TO_INT[e.mood] for e in week_entries if e.mood in MOOD_TO_INT]
            activities = [
                ACTIVITY_TO_INT[e.activity_level]
                for e in week_entries
                if e.activity_level in ACTIVITY_TO_INT
            ]
            sleeps = [
                SLEEP_TO_INT[e.sleep_quality]
                for e in week_entries
                if e.sleep_quality in SLEEP_TO_INT
            ]
            result.append(
                WeeklyHistoryItem(
                    week_start=week_start,
                    avg_mood=_avg(moods),
                    avg_activity=_avg(activities),
                    avg_sleep=_avg(sleeps),
                )
            )
        return result

    def get_monthly(self, user_id: int, year: int, month: int) -> list[MonthlyHistoryItem]:
        """Return average mood/activity grouped by ISO week for a given calendar month."""
        self._require_user(user_id)
        # Include full weeks that overlap with the month
        start = date(year, month, 1)
        if month == 12:
            end = date(year + 1, 1, 1) - timedelta(days=1)
        else:
            end = date(year, month + 1, 1) - timedelta(days=1)

        entries = self.entry_repo.list_range(user_id, start, end)

        weeks: dict[tuple[int, date], list] = {}
        for e in entries:
            week_start = e.date - timedelta(days=e.date.weekday())
            iso_week = e.date.isocalendar()[1]
            key = (iso_week, week_start)
            weeks.setdefault(key, []).append(e)

        result = []
        for (iso_week, week_start) in sorted(weeks):
            week_entries = weeks[(iso_week, week_start)]
            moods = [MOOD_TO_INT[e.mood] for e in week_entries if e.mood in MOOD_TO_INT]
            activities = [
                ACTIVITY_TO_INT[e.activity_level]
                for e in week_entries
                if e.activity_level in ACTIVITY_TO_INT
            ]
            sleeps = [
                SLEEP_TO_INT[e.sleep_quality]
                for e in week_entries
                if e.sleep_quality in SLEEP_TO_INT
            ]
            result.append(
                MonthlyHistoryItem(
                    week_number=iso_week,
                    week_start=week_start,
                    avg_mood=_avg(moods),
                    avg_activity=_avg(activities),
                    avg_sleep=_avg(sleeps),
                )
            )
        return result
