from __future__ import annotations

import asyncio
import os

from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage

from app.bot.handlers import router
from app.config import settings
from app.db.base import Base
from app.db.session import engine


async def main() -> None:
	if not settings.bot_token:
		raise RuntimeError("BOT_TOKEN is not set")

	# Ensure DB tables exist
	Base.metadata.create_all(bind=engine)

	bot = Bot(token=settings.bot_token)
	dp = Dispatcher(storage=MemoryStorage())
	dp.include_router(router)
	await dp.start_polling(bot)


if __name__ == "__main__":
	asyncio.run(main())

