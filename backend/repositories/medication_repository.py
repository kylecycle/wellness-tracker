from sqlalchemy.orm import Session

from models import Medication


class MedicationRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_for_user(self, user_id: int, active_only: bool = False) -> list[Medication]:
        q = self.db.query(Medication).filter(Medication.user_id == user_id)
        if active_only:
            q = q.filter(Medication.is_active == True)  # noqa: E712
        return q.order_by(Medication.created_at).all()

    def get(self, medication_id: int) -> Medication | None:
        return self.db.query(Medication).filter(Medication.id == medication_id).first()

    def create(self, user_id: int, name: str) -> Medication:
        med = Medication(user_id=user_id, name=name)
        self.db.add(med)
        self.db.flush()
        return med

    def update(
        self, medication: Medication, name: str | None = None, is_active: bool | None = None
    ) -> Medication:
        if name is not None:
            medication.name = name
        if is_active is not None:
            medication.is_active = is_active
        self.db.flush()
        return medication
