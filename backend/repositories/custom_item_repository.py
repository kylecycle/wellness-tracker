from sqlalchemy.orm import Session

from models import CustomItemDefinition, CustomItemLog


class CustomItemRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    # --- Definitions ---

    def list_definitions(
        self, user_id: int, active_only: bool = False
    ) -> list[CustomItemDefinition]:
        q = self.db.query(CustomItemDefinition).filter(
            CustomItemDefinition.user_id == user_id
        )
        if active_only:
            q = q.filter(CustomItemDefinition.is_active == True)  # noqa: E712
        return q.order_by(CustomItemDefinition.created_at).all()

    def get_definition(self, definition_id: int) -> CustomItemDefinition | None:
        return (
            self.db.query(CustomItemDefinition)
            .filter(CustomItemDefinition.id == definition_id)
            .first()
        )

    def create_definition(self, user_id: int, name: str) -> CustomItemDefinition:
        defn = CustomItemDefinition(user_id=user_id, name=name)
        self.db.add(defn)
        self.db.flush()
        return defn

    def update_definition(
        self,
        defn: CustomItemDefinition,
        name: str | None = None,
        is_active: bool | None = None,
    ) -> CustomItemDefinition:
        if name is not None:
            defn.name = name
        if is_active is not None:
            defn.is_active = is_active
        self.db.flush()
        return defn

    # --- Logs ---

    def get_log(self, log_id: int) -> CustomItemLog | None:
        return self.db.query(CustomItemLog).filter(CustomItemLog.id == log_id).first()

    def create_log(
        self, entry_id: int, definition_id: int, completed: bool = False
    ) -> CustomItemLog:
        log = CustomItemLog(
            daily_entry_id=entry_id,
            custom_item_definition_id=definition_id,
            completed=completed,
        )
        self.db.add(log)
        self.db.flush()
        return log

    def update_log(self, log: CustomItemLog, completed: bool) -> CustomItemLog:
        log.completed = completed
        self.db.flush()
        return log

    def list_logs_for_entry(self, entry_id: int) -> list[CustomItemLog]:
        return (
            self.db.query(CustomItemLog)
            .filter(CustomItemLog.daily_entry_id == entry_id)
            .all()
        )
