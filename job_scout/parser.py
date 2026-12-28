"""Parse raw job-posting text into structured fields (regex, deterministic)."""
from __future__ import annotations
import re
from .models import JobPosting
from .taxonomy import SYNONYMS

SENIORITY_WORDS = [
    ("lead", r"\b(lead|principal|staff|head of)\b"),
    ("senior", r"\b(senior|sr\.?|experienced)\b"),
    ("junior", r"\b(junior|jr\.?|entry[- ]level|fresher|intern)\b"),
    ("mid", r"\b(mid[- ]level|intermediate)\b"),
]
WORK_MODEL_WORDS = [
    ("remote", r"\b(remote|work from home|wfh)\b"),
    ("hybrid", r"\bhybrid\b"),
    ("onsite", r"\b(on[- ]?site|in[- ]office|physical)\b"),
]
AREAS = ["G-11", "G-10", "G-9", "F-7", "F-8", "F-10", "F-11", "I-8", "I-9",
         "I-10", "E-11", "Bani Gala", "Blue Area", "DHA", "Bahria Town",
         "Saddar", "PWD", "PWD Housing", "Chaklala", "Satellite Town",
         "Commercial Market", "Murree Road", "Faizabad"]


def _salary(text: str):
    t = text.lower().replace(",", "")
    m = re.search(r"(?:pkr|rs\.?)?\s*(\d{2,3})\s*k\s*(?:-|to)\s*(?:pkr|rs\.?)?\s*(\d{2,3})\s*k", t)
    if m:
        return int(m.group(1)) * 1000, int(m.group(2)) * 1000
    m = re.search(r"(?:pkr|rs\.?)\s*(\d{4,7})\s*(?:-|to)\s*(?:pkr|rs\.?)?\s*(\d{4,7})", t)
    if m:
        return int(m.group(1)), int(m.group(2))
    m = re.search(r"(?:salary|pay)[^0-9]{0,20}(\d{2,3})\s*k\b", t)
    if m:
        v = int(m.group(1)) * 1000
        return v, v
    return None, None


def _skills(text: str):
    t = " " + re.sub(r"[^a-z0-9+#/ ]", " ", text.lower()) + " "
    found = []
    for canon, aliases in SYNONYMS.items():
        for term in [canon] + aliases:
            if f" {term} " in t or f" {term}s " in t:
                found.append(canon)
                break
    return found


def parse_posting(raw: str, job_id: str = "job-1") -> JobPosting:
    """Parse 'Title at Company, Area ...' style free text."""
    text = " ".join(str(raw).split())
    low = text.lower()
    title, company = text, ""
    m = re.match(r"(.+?)\s+(?:at|@|-)\s+([^,.\n]+)", text, re.I)
    if m:
        title, company = m.group(1).strip(), m.group(2).strip()
    area = next((a for a in AREAS if a.lower() in low), "")
    location = ("Islamabad" if any(x in low for x in ("islamabad", "g-", "f-", "i-", "e-", "blue area", "bani gala"))
                else "Rawalpindi" if any(x in low for x in ("rawalpindi", "saddar", "satellite", "murree road", "chaklala"))
                else "")
    seniority = next((name for name, pat in SENIORITY_WORDS if re.search(pat, low)), "")
    work_model = next((name for name, pat in WORK_MODEL_WORDS if re.search(pat, low)), "")
    smin, smax = _salary(text)
    return JobPosting(id=job_id, title=title, company=company, location=location,
                      area=area, skills=_skills(text), salary_min=smin,
                      salary_max=smax, seniority=seniority,
                      work_model=work_model, description=text)
