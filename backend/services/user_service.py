from sqlalchemy.orm import Session

from models import User, Family
from repositories import UserRepository
from schemas import UserCreate, UserUpdate, UserResponse


class UserService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = UserRepository(db)

    def list_users(self) -> list[UserResponse]:
        users = self.repo.list_all()
        return [UserResponse.model_validate(u) for u in users]

    def get_user(self, user_id: int) -> User:
        user = self.repo.get(user_id)
        if user is None:
            raise ValueError(f"User {user_id} not found")
        return user

    def create_user(self, data: UserCreate) -> UserResponse:
        if data.family_id is not None:
            family = self.repo.get_family(data.family_id)
            if family is None:
                raise ValueError(f"Family {data.family_id} not found")
        else:
            family = self.repo.get_or_create_default_family()

        user = self.repo.create(family_id=family.id, name=data.name)
        self.db.commit()
        self.db.refresh(user)
        return UserResponse.model_validate(user)

    def delete_user(self, user_id: int) -> None:
        user = self.get_user(user_id)
        self.repo.delete(user)
        self.db.commit()

    def update_user(self, user_id: int, data: UserUpdate) -> UserResponse:
        user = self.get_user(user_id)
        user = self.repo.update(user, name=data.name)
        self.db.commit()
        self.db.refresh(user)
        return UserResponse.model_validate(user)
