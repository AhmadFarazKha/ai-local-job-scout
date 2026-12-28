"""Physical-visit route planner: group by area, order stops, time estimates.

Distances are rough planning estimates between named areas (synthetic
coordinates in km relative to Faizabad interchange), not live traffic data.
"""
from __future__ import annotations
import math

# Approximate (x, y) km offsets from Faizabad, for ordering only.
AREA_COORDS = {
    "Faizabad": (0, 0), "I-8": (-1, 2), "I-9": (-3, 2), "I-10": (-5, 2),
    "G-9": (-4, 4), "G-10": (-6, 4), "G-11": (-8, 4), "F-7": (-4, 7),
    "F-8": (-6, 7), "F-10": (-8, 7), "F-11": (-10, 7), "E-11": (-11, 9),
    "Blue Area": (-3, 6), "Bani Gala": (4, 3), "DHA": (3, -4),
    "Bahria Town": (2, -9), "PWD": (1, -6), "PWD Housing": (1, -6),
    "Saddar": (2, -3), "Chaklala": (4, -5), "Satellite Town": (0, -6),
    "Commercial Market": (-1, -7), "Murree Road": (0, -2),
}
AVG_SPEED_KMH = 28.0
VISIT_MINUTES = 35


def _dist(a, b):
    ax, ay = AREA_COORDS.get(a, (0, 0))
    bx, by = AREA_COORDS.get(b, (0, 0))
    return math.hypot(ax - bx, ay - by)


def plan_visits(ranked, top_n: int = 8, start_area: str = "Faizabad"):
    """Nearest-neighbour ordering of the top-N onsite/hybrid jobs."""
    stops = [r for r in ranked[:top_n] if r.job.work_model != "remote"]
    remaining = list(stops)
    route, current, total_km = [], start_area, 0.0
    while remaining:
        nxt = min(remaining, key=lambda r: _dist(current, r.job.area or current))
        leg = _dist(current, nxt.job.area or current)
        total_km += leg
        route.append({"order": len(route) + 1, "job_id": nxt.job.id,
                      "title": nxt.job.title, "company": nxt.job.company,
                      "area": nxt.job.area or "not stated",
                      "leg_km": round(leg, 1),
                      "travel_minutes": round(leg / AVG_SPEED_KMH * 60),
                      "visit_minutes": VISIT_MINUTES})
        current = nxt.job.area or current
        remaining.remove(nxt)
    total_minutes = sum(s["travel_minutes"] + s["visit_minutes"] for s in route)
    groups = {}
    for s in route:
        groups.setdefault(s["area"], []).append(s["job_id"])
    return {"start_area": start_area, "stops": route, "area_groups": groups,
            "total_km": round(total_km, 1), "total_minutes": total_minutes,
            "note": "Planning estimate only: straight-line area offsets, "
                    f"{AVG_SPEED_KMH:g} km/h average, {VISIT_MINUTES} min per visit. "
                    "Confirm addresses and timings before travelling."}
