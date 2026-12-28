"""Hard-constraint filtering, then deterministic multi-factor reranking.

Explanations are generated ONLY from the precomputed factor scores, so the
text can never claim more than the numbers say.
"""
from __future__ import annotations
from .taxonomy import skill_match, canonical_set
from .tfidf import TfidfIndex

DEFAULT_WEIGHTS = {"skill": 0.35, "semantic": 0.20, "experience": 0.15,
                   "location": 0.12, "salary": 0.10, "company": 0.08}
_SENIORITY_YEARS = {"junior": (0, 2), "mid": (2, 5), "senior": (5, 10), "lead": (8, 99)}


def hard_filter(jobs, profile):
    """Returns (kept, rejected) where rejected = [(job, reason), ...]."""
    kept, rejected = [], []
    for job in jobs:
        reason = ""
        if profile.work_models and job.work_model and job.work_model not in profile.work_models:
            reason = f"work model {job.work_model} not accepted"
        elif profile.seniorities and job.seniority and job.seniority not in profile.seniorities:
            reason = f"seniority {job.seniority} not targeted"
        elif (profile.min_salary and job.salary_max and job.salary_max < profile.min_salary):
            reason = f"salary max {job.salary_max} below floor {profile.min_salary}"
        if reason:
            rejected.append((job, reason))
        else:
            kept.append(job)
    return kept, rejected


def _experience_score(job, profile):
    if job.seniority not in _SENIORITY_YEARS:
        return 0.6
    lo, hi = _SENIORITY_YEARS[job.seniority]
    y = profile.years_experience
    if lo <= y <= hi:
        return 1.0
    if y > hi:
        return max(0.4, 1.0 - 0.08 * (y - hi))
    return max(0.1, 1.0 - 0.25 * (lo - y))


def _location_score(job, profile):
    if not profile.preferred_areas:
        return 0.6
    prefs = [p.lower() for p in profile.preferred_areas]
    if job.area and job.area.lower() in prefs:
        return 1.0
    if job.work_model == "remote":
        return 0.8
    if job.location and job.location.lower() in prefs:
        return 0.7
    return 0.3 if job.area or job.location else 0.5


def _salary_score(job, profile):
    if not job.salary_max:
        return 0.5
    if not profile.min_salary:
        return 0.7
    ratio = job.salary_max / profile.min_salary
    return max(0.0, min(1.0, 0.5 + 0.5 * (ratio - 1.0)))


def _company_score(job):
    """Completeness proxy only — never a claim about a real company."""
    score = 0.4
    if job.company:
        score += 0.2
    if job.salary_max:
        score += 0.2
    if len(job.description) >= 80:
        score += 0.2
    return min(1.0, score)


def _explain(job, factors, profile):
    lines = []
    matched = sorted(canonical_set(profile.skills) & canonical_set(job.skills))
    lines.append(f"Skill match {factors['skill']:.0%}"
                 + (f" (exact: {', '.join(matched)})" if matched else " (no exact skill overlap)"))
    lines.append(f"Semantic similarity {factors['semantic']:.0%} between profile summary and posting text")
    lines.append(f"Experience fit {factors['experience']:.0%} for {job.seniority or 'unspecified'} level "
                 f"vs {profile.years_experience:g} years")
    lines.append(f"Location fit {factors['location']:.0%} ({job.area or job.location or 'area not stated'})")
    if job.salary_max:
        lines.append(f"Salary fit {factors['salary']:.0%} (up to PKR {job.salary_max:,}/month)")
    else:
        lines.append(f"Salary fit {factors['salary']:.0%} (salary not stated in posting)")
    lines.append(f"Posting completeness {factors['company']:.0%} (fields present, not a company rating)")
    return lines


def rank(jobs, profile, weights=None):
    from .models import RankedJob
    w = dict(DEFAULT_WEIGHTS)
    if weights:
        w.update({k: float(v) for k, v in weights.items() if k in w})
    total_w = sum(w.values()) or 1.0
    w = {k: v / total_w for k, v in w.items()}
    docs = [f"{j.title} {' '.join(j.skills)} {j.description}" for j in jobs]
    index = TfidfIndex(docs) if docs else None
    query = f"{' '.join(profile.skills)} {profile.summary}"
    ranked = []
    for i, job in enumerate(jobs):
        factors = {
            "skill": skill_match(profile.skills, job.skills),
            "semantic": index.similarity(query, i) if index else 0.0,
            "experience": _experience_score(job, profile),
            "location": _location_score(job, profile),
            "salary": _salary_score(job, profile),
            "company": _company_score(job),
        }
        total = sum(w[k] * factors[k] for k in w)
        ranked.append(RankedJob(job=job, total=total, factors=factors,
                                explanation=_explain(job, factors, profile)))
    ranked.sort(key=lambda r: (-r.total, r.job.id))
    return ranked
