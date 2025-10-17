from __future__ import annotations

from typing import Optional

from aiogram import Router, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from app.bot.keyboard import csat_keyboard, nps_keyboard, issue_categories_keyboard
from app.bot.state import FeedbackStates, IssueStates
from app.config import settings
from app.db.models import Survey, Response, Issue
from app.db.session import db_session


router = Router()


@router.message(Command("start"))
async def cmd_start(message: Message) -> None:
	await message.answer(
		"Welcome! Use /feedback to rate our service, /issue to report a problem, or /report to see metrics (admins)."
	)


@router.message(Command("feedback"))
async def cmd_feedback(message: Message, state: FSMContext) -> None:
	# Choose between CSAT (1-5) or NPS (0-10) based on existing surveys
	with db_session() as db:
		csat_survey: Optional[Survey] = db.query(Survey).filter(Survey.type == "csat").first()
		nps_survey: Optional[Survey] = db.query(Survey).filter(Survey.type == "nps").first()
		if not csat_survey:
			csat_survey = Survey(title="CSAT", description="Rate from 1 to 5", type="csat")
			db.add(csat_survey)
		if not nps_survey:
			nps_survey = Survey(title="NPS", description="Rate from 0 to 10", type="nps")
			db.add(nps_survey)

	await message.answer("Choose rating type: CSAT (1-5) or NPS (0-10)? Send 'csat' or 'nps'.")
	await state.set_state(FeedbackStates.rating)


@router.message(FeedbackStates.rating, F.text.lower().in_({"csat", "nps"}))
async def choose_scale(message: Message, state: FSMContext) -> None:
	scale = message.text.lower()
	await state.update_data(scale=scale)
	if scale == "csat":
		await message.answer("Send your rating (1-5)", reply_markup=csat_keyboard())
	else:
		await message.answer("Send your rating (0-10)", reply_markup=nps_keyboard())


@router.message(FeedbackStates.rating, F.text.regexp(r"^([0-9]|10)$|^[1-5]$"))
async def collect_rating(message: Message, state: FSMContext) -> None:
	data = await state.get_data()
	scale = data.get("scale")
	try:
		rating = int(message.text)
	except Exception:
		await message.answer("Please send a valid number.")
		return
	if scale == "csat" and not (1 <= rating <= 5):
		await message.answer("Rating must be 1-5.")
		return
	if scale == "nps" and not (0 <= rating <= 10):
		await message.answer("Rating must be 0-10.")
		return
	await state.update_data(rating=rating)
	await message.answer("Optionally add a comment, or send '-' to skip.")
	await state.set_state(FeedbackStates.comment)


@router.message(FeedbackStates.comment)
async def collect_comment(message: Message, state: FSMContext) -> None:
	data = await state.get_data()
	rating = int(data.get("rating"))
	scale = data.get("scale")
	comment = None if message.text.strip() == "-" else message.text.strip()
	user_id = message.from_user.id if message.from_user else 0

	with db_session() as db:
		# pick survey by scale
		survey = db.query(Survey).filter(Survey.type == ("csat" if scale == "csat" else "nps")).first()
		resp = Response(survey_id=survey.id, user_id=user_id, rating=rating, comment=comment)
		db.add(resp)

	await message.answer("Thanks! Your feedback has been recorded.")
	await state.clear()


@router.message(Command("issue"))
async def cmd_issue(message: Message, state: FSMContext) -> None:
	cats = ["Staff", "Speed", "Product", "Cleanliness", "Other"]
	await state.update_data(categories=cats)
	await message.answer("Choose a category:", reply_markup=issue_categories_keyboard(cats))
	await state.set_state(IssueStates.category)


@router.message(IssueStates.category)
async def issue_category(message: Message, state: FSMContext) -> None:
	data = await state.get_data()
	cats: list[str] = data.get("categories", [])
	cat = message.text.strip()
	if cat not in cats:
		await message.answer("Please choose a category from the keyboard.")
		return
	await state.update_data(category=cat)
	await message.answer("Describe the issue in one message.")
	await state.set_state(IssueStates.description)


@router.message(IssueStates.description)
async def issue_description(message: Message, state: FSMContext) -> None:
	data = await state.get_data()
	category = data.get("category")
	desc = message.text.strip()
	user_id = message.from_user.id if message.from_user else 0
	with db_session() as db:
		issue = Issue(user_id=user_id, category=category, description=desc)
		db.add(issue)
	await message.answer("Issue reported. Thank you!")
	await state.clear()


@router.message(Command("report"))
async def cmd_report(message: Message) -> None:
	user_id = message.from_user.id if message.from_user else 0
	if user_id not in settings.admin_user_ids:
		await message.answer("You are not authorized to view reports.")
		return
	with db_session() as db:
		csat = db.query(Survey).filter(Survey.type == "csat").first()
		nps = db.query(Survey).filter(Survey.type == "nps").first()
		csat_count = len(csat.responses) if csat else 0
		nps_count = len(nps.responses) if nps else 0
		issues_open = db.query(Issue).filter(Issue.status != "resolved").count()
	await message.answer(
		f"Responses — CSAT: {csat_count}, NPS: {nps_count}\nOpen issues: {issues_open}"
	)

