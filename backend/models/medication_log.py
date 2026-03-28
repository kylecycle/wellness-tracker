from datetime import datetime

from sqlalchemy import ForeignKey, Boolean, DateTime, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from .base import Base


class MedicationLog(Base):
    __tablename__ = "medication_logs"
    __table_args__ = (
        UniqueConstraint("daily_entry_id", "medication_id", name="uq_entry_medication"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    daily_entry_id: Mapped[int] = mapped_column(ForeignKey("daily_entries.id"), nullable=False)
    medication_id: Mapped[int] = mapped_column(ForeignKey("medications.id"), nullable=False)
    taken: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )

    daily_entry: Mapped["DailyEntry"] = relationship("DailyEntry", back_populates="medication_logs")  # type: ignore[name-defined]
    medication: Mapped["Medication"] = relationship("Medication", back_populates="logs")  # type: ignore[name-defined]
