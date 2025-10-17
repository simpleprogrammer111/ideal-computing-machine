from __future__ import annotations

from aiogram.types import ReplyKeyboardMarkup, KeyboardButton


def csat_keyboard() -> ReplyKeyboardMarkup:
	rows = [
		[KeyboardButton(text=str(i)) for i in range(1, 6)],
	]
	return ReplyKeyboardMarkup(keyboard=rows, resize_keyboard=True, one_time_keyboard=True)


def nps_keyboard() -> ReplyKeyboardMarkup:
	row1 = [KeyboardButton(text=str(i)) for i in range(0, 6)]
	row2 = [KeyboardButton(text=str(i)) for i in range(6, 11)]
	return ReplyKeyboardMarkup(keyboard=[row1, row2], resize_keyboard=True, one_time_keyboard=True)


def issue_categories_keyboard(categories: list[str]) -> ReplyKeyboardMarkup:
	rows: list[list[KeyboardButton]] = []
	row: list[KeyboardButton] = []
	for idx, cat in enumerate(categories, start=1):
		row.append(KeyboardButton(text=cat))
		if idx % 3 == 0:
			rows.append(row)
			row = []
	if row:
		rows.append(row)
	return ReplyKeyboardMarkup(keyboard=rows, resize_keyboard=True, one_time_keyboard=True)

