from sqlalchemy.orm import Session

from repositories import UserRepository, MedicationRepository, CustomItemRepository
from schemas.config import ConfigImport


class ConfigService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.user_repo = UserRepository(db)
        self.med_repo = MedicationRepository(db)
        self.custom_repo = CustomItemRepository(db)

    def import_config(self, config: ConfigImport) -> dict[str, int]:
        """
        Idempotent import: matches by name within scope.
        Returns counts of created/updated records.
        """
        stats: dict[str, int] = {
            "families": 0,
            "users": 0,
            "medications": 0,
            "custom_items": 0,
        }

        existing_families = {f.name: f for f in self.user_repo.list_families()}

        for family_config in config.families:
            if family_config.name in existing_families:
                family = existing_families[family_config.name]
            else:
                family = self.user_repo.create_family(family_config.name)
                stats["families"] += 1

            existing_users = {u.name: u for u in self.user_repo.list_all() if u.family_id == family.id}

            for user_config in family_config.users:
                if user_config.name in existing_users:
                    user = existing_users[user_config.name]
                else:
                    user = self.user_repo.create(family_id=family.id, name=user_config.name)
                    stats["users"] += 1

                existing_meds = {
                    m.name: m for m in self.med_repo.list_for_user(user.id)
                }
                for med_config in user_config.medications:
                    if med_config.name in existing_meds:
                        med = existing_meds[med_config.name]
                        if med.is_active != med_config.is_active:
                            self.med_repo.update(med, is_active=med_config.is_active)
                    else:
                        self.med_repo.create(user_id=user.id, name=med_config.name)
                        stats["medications"] += 1

                existing_items = {
                    d.name: d for d in self.custom_repo.list_definitions(user.id)
                }
                for item_config in user_config.custom_items:
                    if item_config.name in existing_items:
                        item = existing_items[item_config.name]
                        if item.is_active != item_config.is_active:
                            self.custom_repo.update_definition(item, is_active=item_config.is_active)
                    else:
                        self.custom_repo.create_definition(user_id=user.id, name=item_config.name)
                        stats["custom_items"] += 1

        self.db.commit()
        return stats
