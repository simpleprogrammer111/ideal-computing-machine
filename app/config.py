from __future__ import annotations

import os
from dataclasses import dataclass
from typing import List


def _parse_admin_ids(value: str | None) -> List[int]:
	if not value:
		return []
	return [int(x.strip()) for x in value.split(',') if x.strip()]


@dataclass
class Settings:
	bot_token: str
	database_url: str
	admin_user_ids: List[int]

	@staticmethod
	def from_env() -> "Settings":
		return Settings(
			bot_token=os.getenv("BOT_TOKEN", ""),
			database_url=os.getenv("DATABASE_URL", "sqlite:///./data/app.db"),
			admin_user_ids=_parse_admin_ids(os.getenv("ADMIN_USER_IDS")),
		)


settings = Settings.from_env()

