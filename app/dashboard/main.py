from __future__ import annotations

from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session

from app.analytics.metrics import compute_csat, compute_nps
from app.db.models import Survey, Issue
from app.db.session import db_session


app = FastAPI(title="Service Quality Dashboard")


def get_db():
	with db_session() as db:
		yield db


@app.get("/", response_class=HTMLResponse)
async def index(db: Session = Depends(get_db)):
	csat = db.query(Survey).filter(Survey.type == "csat").first()
	nps = db.query(Survey).filter(Survey.type == "nps").first()
	csat_score = compute_csat(csat.responses) if csat else 0.0
	nps_score = compute_nps(nps.responses) if nps else 0.0
	open_issues = db.query(Issue).filter(Issue.status != "resolved").count()
	return (
		"<h2>Service Quality</h2>"
		f"<p>CSAT: {csat_score:.1f}%</p>"
		f"<p>NPS: {nps_score:.1f}</p>"
		f"<p>Open issues: {open_issues}</p>"
	)


@app.get("/metrics")
async def metrics(db: Session = Depends(get_db)):
	csat = db.query(Survey).filter(Survey.type == "csat").first()
	nps = db.query(Survey).filter(Survey.type == "nps").first()
	return {
		"csat_percent": compute_csat(csat.responses) if csat else 0.0,
		"nps": compute_nps(nps.responses) if nps else 0.0,
		"open_issues": db.query(Issue).filter(Issue.status != "resolved").count(),
	}

