from __future__ import annotations

from datetime import datetime
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import func


class Base(DeclarativeBase):
	pass


class TimestampMixin:
	created_at: Mapped[datetime] = mapped_column(default_factory=datetime.utcnow, nullable=False)
	updated_at: Mapped[datetime] = mapped_column(default_factory=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

