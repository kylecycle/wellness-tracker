from sqlalchemy.orm import Session

from models import MedicationLog


class MedicationLogRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get(self, entry_id: int, medication_id: int) -> MedicationLog | None:
        return (
            self.db.query(MedicationLog)
            .filter(
                MedicationLog.daily_entry_id == entry_id,
                MedicationLog.medication_id == medication_id,
            )
            .first()
        )

    def get_by_id(self, log_id: int) -> MedicationLog | None:
        return self.db.query(MedicationLog).filter(MedicationLog.id == log_id).first()

    def upsert(self, entry_id: int, medication_id: int, taken: bool) -> MedicationLog:
        log = self.get(entry_id, medication_id)
        if log is None:
            log = MedicationLog(
                daily_entry_id=entry_id, medication_id=medication_id, taken=taken
            )
            self.db.add(log)
        else:
            log.taken = taken
        self.db.flush()
        return log

    def list_for_entry(self, entry_id: int) -> list[MedicationLog]:
        return (
            self.db.query(MedicationLog)
            .filter(MedicationLog.daily_entry_id == entry_id)
            .all()
        )
