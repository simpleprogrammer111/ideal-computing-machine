from __future__ import annotations

from aiogram.fsm.state import StatesGroup, State


class FeedbackStates(StatesGroup):
	rating = State()
	comment = State()


class IssueStates(StatesGroup):
	category = State()
	description = State()

