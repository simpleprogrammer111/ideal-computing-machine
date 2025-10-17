from __future__ import annotations

import argparse
import os
import pandas as pd

from app.db.session import db_session
from app.db.models import Response, Issue, Survey
from app.db.base import Base
from app.db.session import engine


def export(out_dir: str) -> None:
	os.makedirs(out_dir, exist_ok=True)
	with db_session() as db:
		# Ensure tables exist
		Base.metadata.create_all(bind=engine)

		responses = db.query(Response).all()
		issues = db.query(Issue).all()

		resp_rows = [
			{
				"id": r.id,
				"survey_id": r.survey_id,
				"user_id": r.user_id,
				"rating": r.rating,
				"comment": r.comment,
				"created_at": r.created_at,
			}
			for r in responses
		]
		iss_rows = [
			{
				"id": i.id,
				"user_id": i.user_id,
				"category": i.category,
				"description": i.description,
				"status": i.status,
				"created_at": i.created_at,
			}
			for i in issues
		]

		pd.DataFrame(resp_rows).to_csv(os.path.join(out_dir, "responses.csv"), index=False)
		pd.DataFrame(iss_rows).to_csv(os.path.join(out_dir, "issues.csv"), index=False)


if __name__ == "__main__":
	parser = argparse.ArgumentParser(description="Export data to CSV")
	parser.add_argument("--out", default="exports", help="Output directory")
	args = parser.parse_args()
	export(args.out)

