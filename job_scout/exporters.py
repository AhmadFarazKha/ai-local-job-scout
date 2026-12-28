"""Export ranked results as JSON, CSV, or Markdown."""
from __future__ import annotations
import csv
import io
import json


def to_json(ranked, visit_plan=None) -> str:
    payload = {"ranked": [r.to_dict() for r in ranked]}
    if visit_plan:
        payload["visit_plan"] = visit_plan
    return json.dumps(payload, indent=2, ensure_ascii=False)


def to_csv(ranked) -> str:
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["rank", "id", "title", "company", "area", "work_model",
                     "seniority", "salary_max_pkr", "total", "skill",
                     "semantic", "experience", "location", "salary", "company_completeness"])
    for i, r in enumerate(ranked, 1):
        j, f = r.job, r.factors
        writer.writerow([i, j.id, j.title, j.company, j.area, j.work_model,
                         j.seniority, j.salary_max or "", round(r.total, 4),
                         round(f["skill"], 4), round(f["semantic"], 4),
                         round(f["experience"], 4), round(f["location"], 4),
                         round(f["salary"], 4), round(f["company"], 4)])
    return buf.getvalue()


def to_markdown(ranked, visit_plan=None) -> str:
    lines = ["# Ranked local jobs", "",
             "| # | Title | Company | Area | Score | Skill | Salary max (PKR) |",
             "|---|-------|---------|------|-------|-------|------------------|"]
    for i, r in enumerate(ranked, 1):
        j = r.job
        lines.append(f"| {i} | {j.title} | {j.company} | {j.area or '-'} | "
                     f"{r.total:.3f} | {r.factors['skill']:.0%} | "
                     f"{j.salary_max:,} |" if j.salary_max else
                     f"| {i} | {j.title} | {j.company} | {j.area or '-'} | "
                     f"{r.total:.3f} | {r.factors['skill']:.0%} | not stated |")
    if visit_plan and visit_plan["stops"]:
        lines += ["", "## Visit plan", "",
                  f"Start: {visit_plan['start_area']} · ~{visit_plan['total_km']} km · "
                  f"~{visit_plan['total_minutes']} min total", ""]
        for s in visit_plan["stops"]:
            lines.append(f"{s['order']}. {s['title']} — {s['company']} ({s['area']}), "
                         f"{s['leg_km']} km leg, {s['travel_minutes']} min travel")
        lines += ["", f"_{visit_plan['note']}_"]
    return "\n".join(lines) + "\n"
