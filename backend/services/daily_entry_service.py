from datetime import date

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from models import DailyEntry
from models.daily_entry import Mood, ActivityLevel, SleepQuality
from repositories import (
    DailyEntryRepository,
    MedicationLogRepository,
    CustomItemRepository,
    UserRepository,
    MedicationRepository,
)
from schemas import (
    DailyEntryCreate,
    DailyEntryUpdate,
    DailyEntryResponse,
    MedicationLogUpdate,
    MedicationLogResponse,
    CustomItemLogCreate,
    CustomItemLogUpdate,
    CustomItemLogResponse,
)


class DuplicateEntryError(Exception):
    pass


class DailyEntryService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.entry_repo = DailyEntryRepository(db)
        self.med_log_repo = MedicationLogRepository(db)
        self.custom_item_repo = CustomItemRepository(db)
        self.user_repo = UserRepository(db)
        self.med_repo = MedicationRepository(db)

    def _require_user(self, user_id: int) -> None:
        if self.user_repo.get(user_id) is None:
            raise ValueError(f"User {user_id} not found")

    def _require_entry(self, user_id: int, entry_date: date) -> DailyEntry:
        entry = self.entry_repo.get_by_date(user_id, entry_date)
        if entry is None:
            raise ValueError(f"No entry for user {user_id} on {entry_date}")
        return entry

    def get_entry(self, user_id: int, entry_date: date) -> DailyEntryResponse | None:
        self._require_user(user_id)
        entry = self.entry_repo.get_by_date(user_id, entry_date)
        if entry is None:
            return None
        return DailyEntryResponse.model_validate(entry)

    def create_entry(self, user_id: int, data: DailyEntryCreate) -> DailyEntryResponse:
        self._require_user(user_id)
        existing = self.entry_repo.get_by_date(user_id, data.date)
        if existing is not None:
            raise DuplicateEntryError(f"Entry already exists for {data.date}")
        try:
            entry = self.entry_repo.create(
                user_id=user_id,
                entry_date=data.date,
                mood=data.mood,
                activity_level=data.activity_level,
                sleep_quality=data.sleep_quality,
                journal=data.journal,
            )
            self.db.commit()
            self.db.refresh(entry)
        except IntegrityError:
            self.db.rollback()
            raise DuplicateEntryError(f"Entry already exists for {data.date}")
        # Reload with relations
        entry = self.entry_repo.get_by_date(user_id, data.date)
        return DailyEntryResponse.model_validate(entry)

    def update_entry(
        self, user_id: int, entry_date: date, data: DailyEntryUpdate
    ) -> DailyEntryResponse:
        self._require_user(user_id)
        entry = self._require_entry(user_id, entry_date)
        entry = self.entry_repo.update(
            entry,
            mood=data.mood,
            activity_level=data.activity_level,
            sleep_quality=data.sleep_quality,
            journal=data.journal,
        )
        self.db.commit()
        entry = self.entry_repo.get_by_date(user_id, entry_date)
        return DailyEntryResponse.model_validate(entry)

    def delete_entry(self, user_id: int, entry_date: date) -> None:
        self._require_user(user_id)
        entry = self._require_entry(user_id, entry_date)
        self.entry_repo.delete(entry)
        self.db.commit()

    def set_medication_taken(
        self, user_id: int, entry_date: date, medication_id: int, data: MedicationLogUpdate
    ) -> MedicationLogResponse:
        self._require_user(user_id)
        entry = self._require_entry(user_id, entry_date)
        med = self.med_repo.get(medication_id)
        if med is None or med.user_id != user_id:
            raise ValueError(f"Medication {medication_id} not found for user {user_id}")
        log = self.med_log_repo.upsert(entry.id, medication_id, data.taken)
        self.db.commit()
        self.db.refresh(log)
        return MedicationLogResponse.model_validate(log)

    def add_custom_item_log(
        self, user_id: int, entry_date: date, data: CustomItemLogCreate
    ) -> CustomItemLogResponse:
        self._require_user(user_id)
        entry = self._require_entry(user_id, entry_date)
        defn = self.custom_item_repo.get_definition(data.custom_item_definition_id)
        if defn is None or defn.user_id != user_id:
            raise ValueError(
                f"Custom item definition {data.custom_item_definition_id} not found"
            )
        log = self.custom_item_repo.create_log(
            entry_id=entry.id,
            definition_id=data.custom_item_definition_id,
            completed=data.completed,
        )
        self.db.commit()
        self.db.refresh(log)
        return CustomItemLogResponse.model_validate(log)

    def update_custom_item_log(
        self,
        user_id: int,
        entry_date: date,
        log_id: int,
        data: CustomItemLogUpdate,
    ) -> CustomItemLogResponse:
        self._require_user(user_id)
        entry = self._require_entry(user_id, entry_date)
        log = self.custom_item_repo.get_log(log_id)
        if log is None or log.daily_entry_id != entry.id:
            raise ValueError(f"Custom item log {log_id} not found")
        log = self.custom_item_repo.update_log(log, completed=data.completed)
        self.db.commit()
        self.db.refresh(log)
        return CustomItemLogResponse.model_validate(log)
