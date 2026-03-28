from datetime import date

from sqlalchemy.orm import Session, joinedload

from models import DailyEntry
from models.medication_log import MedicationLog
from models.custom_item import CustomItemLog
from models.daily_entry import Mood, ActivityLevel, SleepQuality


class DailyEntryRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def _with_relations(self, query):  # type: ignore[no-untyped-def]
        return query.options(
            joinedload(DailyEntry.medication_logs).joinedload(MedicationLog.medication),
            joinedload(DailyEntry.custom_item_logs).joinedload(CustomItemLog.definition),
        )

    def get_by_date(self, user_id: int, entry_date: date) -> DailyEntry | None:
        return (
            self._with_relations(
                self.db.query(DailyEntry).filter(
                    DailyEntry.user_id == user_id, DailyEntry.date == entry_date
                )
            ).first()
        )

    def get(self, entry_id: int) -> DailyEntry | None:
        return self._with_relations(
            self.db.query(DailyEntry).filter(DailyEntry.id == entry_id)
        ).first()

    def create(
        self,
        user_id: int,
        entry_date: date,
        mood: Mood | None = None,
        activity_level: ActivityLevel | None = None,
        sleep_quality: SleepQuality | None = None,
        journal: str | None = None,
    ) -> DailyEntry:
        entry = DailyEntry(
            user_id=user_id,
            date=entry_date,
            mood=mood.value if mood else None,
            activity_level=activity_level.value if activity_level else None,
            sleep_quality=sleep_quality.value if sleep_quality else None,
            journal=journal,
        )
        self.db.add(entry)
        self.db.flush()
        return entry

    def update(
        self,
        entry: DailyEntry,
        mood: Mood | None = None,
        activity_level: ActivityLevel | None = None,
        sleep_quality: SleepQuality | None = None,
        journal: str | None = None,
    ) -> DailyEntry:
        if mood is not None:
            entry.mood = mood.value
        if activity_level is not None:
            entry.activity_level = activity_level.value
        if sleep_quality is not None:
            entry.sleep_quality = sleep_quality.value
        if journal is not None:
            entry.journal = journal
        self.db.flush()
        return entry

    def delete(self, entry: DailyEntry) -> None:
        self.db.delete(entry)
        self.db.flush()

    def list_range(self, user_id: int, start: date, end: date) -> list[DailyEntry]:
        return (
            self._with_relations(
                self.db.query(DailyEntry).filter(
                    DailyEntry.user_id == user_id,
                    DailyEntry.date >= start,
                    DailyEntry.date <= end,
                )
            )
            .order_by(DailyEntry.date)
            .all()
        )
