from sqlalchemy.orm import Session

from repositories import CustomItemRepository, UserRepository
from schemas import (
    CustomItemDefinitionCreate,
    CustomItemDefinitionUpdate,
    CustomItemDefinitionResponse,
)


class CustomItemService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = CustomItemRepository(db)
        self.user_repo = UserRepository(db)

    def _require_user(self, user_id: int) -> None:
        if self.user_repo.get(user_id) is None:
            raise ValueError(f"User {user_id} not found")

    def list_definitions(
        self, user_id: int, active_only: bool = False
    ) -> list[CustomItemDefinitionResponse]:
        self._require_user(user_id)
        items = self.repo.list_definitions(user_id, active_only=active_only)
        return [CustomItemDefinitionResponse.model_validate(i) for i in items]

    def create_definition(
        self, user_id: int, data: CustomItemDefinitionCreate
    ) -> CustomItemDefinitionResponse:
        self._require_user(user_id)
        defn = self.repo.create_definition(user_id=user_id, name=data.name)
        self.db.commit()
        self.db.refresh(defn)
        return CustomItemDefinitionResponse.model_validate(defn)

    def update_definition(
        self,
        user_id: int,
        definition_id: int,
        data: CustomItemDefinitionUpdate,
    ) -> CustomItemDefinitionResponse:
        self._require_user(user_id)
        defn = self.repo.get_definition(definition_id)
        if defn is None or defn.user_id != user_id:
            raise ValueError(f"Custom item definition {definition_id} not found")
        defn = self.repo.update_definition(defn, name=data.name, is_active=data.is_active)
        self.db.commit()
        self.db.refresh(defn)
        return CustomItemDefinitionResponse.model_validate(defn)
