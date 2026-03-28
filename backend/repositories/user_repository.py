from sqlalchemy.orm import Session

from models import User, Family


class UserRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_all(self) -> list[User]:
        return self.db.query(User).order_by(User.created_at).all()

    def get(self, user_id: int) -> User | None:
        return self.db.query(User).filter(User.id == user_id).first()

    def create(self, family_id: int, name: str) -> User:
        user = User(family_id=family_id, name=name)
        self.db.add(user)
        self.db.flush()
        return user

    def delete(self, user: User) -> None:
        self.db.delete(user)
        self.db.flush()

    def update(self, user: User, name: str | None = None) -> User:
        if name is not None:
            user.name = name
        self.db.flush()
        return user

    # Family helpers

    def get_or_create_default_family(self) -> Family:
        family = self.db.query(Family).first()
        if family is None:
            family = Family(name="My Family")
            self.db.add(family)
            self.db.flush()
        return family

    def get_family(self, family_id: int) -> Family | None:
        return self.db.query(Family).filter(Family.id == family_id).first()

    def create_family(self, name: str) -> Family:
        family = Family(name=name)
        self.db.add(family)
        self.db.flush()
        return family

    def list_families(self) -> list[Family]:
        return self.db.query(Family).order_by(Family.id).all()
