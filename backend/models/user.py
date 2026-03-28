from datetime import datetime

from sqlalchemy import String, ForeignKey, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from .base import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    family_id: Mapped[int] = mapped_column(ForeignKey("families.id"), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    optional_pin_hash: Mapped[str | None] = mapped_column(String(255), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )

    family: Mapped["Family"] = relationship("Family", back_populates="users")  # type: ignore[name-defined]
    medications: Mapped[list["Medication"]] = relationship("Medication", back_populates="user", cascade="all, delete-orphan")  # type: ignore[name-defined]
    daily_entries: Mapped[list["DailyEntry"]] = relationship("DailyEntry", back_populates="user", cascade="all, delete-orphan")  # type: ignore[name-defined]
    custom_item_definitions: Mapped[list["CustomItemDefinition"]] = relationship("CustomItemDefinition", back_populates="user", cascade="all, delete-orphan")  # type: ignore[name-defined]
