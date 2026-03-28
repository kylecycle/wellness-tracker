from sqlalchemy.orm import Session

from models import Medication
from repositories import MedicationRepository, UserRepository
from schemas import MedicationCreate, MedicationUpdate, MedicationResponse


class MedicationService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = MedicationRepository(db)
        self.user_repo = UserRepository(db)

    def _require_user(self, user_id: int) -> None:
        if self.user_repo.get(user_id) is None:
            raise ValueError(f"User {user_id} not found")

    def _require_medication(self, user_id: int, medication_id: int) -> Medication:
        med = self.repo.get(medication_id)
        if med is None or med.user_id != user_id:
            raise ValueError(f"Medication {medication_id} not found for user {user_id}")
        return med

    def list_medications(self, user_id: int, active_only: bool = False) -> list[MedicationResponse]:
        self._require_user(user_id)
        meds = self.repo.list_for_user(user_id, active_only=active_only)
        return [MedicationResponse.model_validate(m) for m in meds]

    def create_medication(self, user_id: int, data: MedicationCreate) -> MedicationResponse:
        self._require_user(user_id)
        med = self.repo.create(user_id=user_id, name=data.name)
        self.db.commit()
        self.db.refresh(med)
        return MedicationResponse.model_validate(med)

    def update_medication(
        self, user_id: int, medication_id: int, data: MedicationUpdate
    ) -> MedicationResponse:
        med = self._require_medication(user_id, medication_id)
        med = self.repo.update(med, name=data.name, is_active=data.is_active)
        self.db.commit()
        self.db.refresh(med)
        return MedicationResponse.model_validate(med)
