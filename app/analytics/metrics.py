from __future__ import annotations

from typing import Iterable

from app.db.models import Response, Survey


def compute_csat(responses: Iterable[Response]) -> float:
	values = [r.rating for r in responses if r.rating is not None]
	if not values:
		return 0.0
	return sum(values) / (5.0 * len(values)) * 100.0


def compute_nps(responses: Iterable[Response]) -> float:
	promoters = 0
	detractors = 0
	total = 0
	for r in responses:
		if r.rating is None:
			continue
		total += 1
		if r.rating >= 9:
			promoters += 1
		elif r.rating <= 6:
			detractors += 1
	if total == 0:
		return 0.0
	return ((promoters / total) - (detractors / total)) * 100.0

