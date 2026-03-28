from datetime import datetime

from sqlalchemy import String, ForeignKey, Boolean, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from .base import Base


class CustomItemDefinition(Base):
    __tablename__ = "custom_item_definitions"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )

    user: Mapped["User"] = relationship("User", back_populates="custom_item_definitions")  # type: ignore[name-defined]
    logs: Mapped[list["CustomItemLog"]] = relationship("CustomItemLog", back_populates="definition")


class CustomItemLog(Base):
    __tablename__ = "custom_item_logs"

    id: Mapped[int] = mapped_column(primary_key=True)
    daily_entry_id: Mapped[int] = mapped_column(ForeignKey("daily_entries.id"), nullable=False)
    custom_item_definition_id: Mapped[int] = mapped_column(
        ForeignKey("custom_item_definitions.id"), nullable=False
    )
    completed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )

    daily_entry: Mapped["DailyEntry"] = relationship("DailyEntry", back_populates="custom_item_logs")  # type: ignore[name-defined]
    definition: Mapped["CustomItemDefinition"] = relationship("CustomItemDefinition", back_populates="logs")
