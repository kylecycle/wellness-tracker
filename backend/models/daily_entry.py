import enum
from datetime import date, datetime

from sqlalchemy import String, ForeignKey, Date, Text, DateTime, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from .base import Base


class Mood(str, enum.Enum):
    VERY_SICK = "VERY_SICK"
    SICK = "SICK"
    NEUTRAL = "NEUTRAL"
    HAPPY = "HAPPY"
    VERY_HAPPY = "VERY_HAPPY"


class ActivityLevel(str, enum.Enum):
    VERY_LAZY = "VERY_LAZY"
    LAZY = "LAZY"
    NORMAL = "NORMAL"
    ACTIVE = "ACTIVE"
    VERY_ACTIVE = "VERY_ACTIVE"


class SleepQuality(str, enum.Enum):
    VERY_POOR = "VERY_POOR"
    POOR = "POOR"
    FAIR = "FAIR"
    GOOD = "GOOD"
    EXCELLENT = "EXCELLENT"


class DailyEntry(Base):
    __tablename__ = "daily_entries"
    __table_args__ = (UniqueConstraint("user_id", "date", name="uq_user_date"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    date: Mapped[date] = mapped_column(Date, nullable=False)
    mood: Mapped[str | None] = mapped_column(String(20), nullable=True)
    activity_level: Mapped[str | None] = mapped_column(String(20), nullable=True)
    sleep_quality: Mapped[str | None] = mapped_column(String(20), nullable=True)
    journal: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
    )

    user: Mapped["User"] = relationship("User", back_populates="daily_entries")  # type: ignore[name-defined]
    medication_logs: Mapped[list["MedicationLog"]] = relationship("MedicationLog", back_populates="daily_entry", cascade="all, delete-orphan")  # type: ignore[name-defined]
    custom_item_logs: Mapped[list["CustomItemLog"]] = relationship("CustomItemLog", back_populates="daily_entry", cascade="all, delete-orphan")  # type: ignore[name-defined]
