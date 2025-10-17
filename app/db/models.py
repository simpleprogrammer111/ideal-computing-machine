from __future__ import annotations

from datetime import datetime
from typing import Optional
from sqlalchemy import String, Integer, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin


class Survey(Base, TimestampMixin):
	__tablename__ = "surveys"

	id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
	title: Mapped[str] = mapped_column(String(200), nullable=False)
	description: Mapped[Optional[str]] = mapped_column(String(500))
	type: Mapped[str] = mapped_column(String(50), nullable=False, default="csat")  # csat|nps|custom

	responses: Mapped[list["Response"]] = relationship(back_populates="survey", cascade="all, delete-orphan")


class Response(Base, TimestampMixin):
	__tablename__ = "responses"

	id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
	survey_id: Mapped[int] = mapped_column(ForeignKey("surveys.id", ondelete="CASCADE"), nullable=False)
	user_id: Mapped[int] = mapped_column(Integer, index=True, nullable=False)
	rating: Mapped[int] = mapped_column(Integer, nullable=False)  # 1-5 for CSAT, 0-10 for NPS
	comment: Mapped[Optional[str]] = mapped_column(Text)

	survey: Mapped[Survey] = relationship(back_populates="responses")


class Issue(Base, TimestampMixin):
	__tablename__ = "issues"

	id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
	user_id: Mapped[int] = mapped_column(Integer, index=True, nullable=False)
	category: Mapped[str] = mapped_column(String(100), nullable=False)
	description: Mapped[str] = mapped_column(Text, nullable=False)
	status: Mapped[str] = mapped_column(String(30), nullable=False, default="open")  # open|in_progress|resolved

