"""Core data models for AI Local Job Scout (stdlib only)."""
from __future__ import annotations
from dataclasses import dataclass, field, asdict
from typing import Optional


@dataclass
class JobPosting:
    id: str
    title: str
    company: str
    location: str = ""
    area: str = ""                 # neighbourhood / sector for visit planning
    skills: list = field(default_factory=list)
    salary_min: Optional[int] = None   # monthly PKR
    salary_max: Optional[int] = None
    seniority: str = ""            # junior | mid | senior | lead | ""
    work_model: str = ""           # onsite | hybrid | remote | ""
    description: str = ""
    source: str = "synthetic"
    dup_group: str = ""            # ground-truth label, synthetic sets only

    def to_dict(self):
        return asdict(self)


@dataclass
class CandidateProfile:
    name: str = "Candidate"
    skills: list = field(default_factory=list)
    years_experience: float = 0.0
    preferred_areas: list = field(default_factory=list)
    min_salary: Optional[int] = None
    work_models: list = field(default_factory=list)   # empty = any
    seniorities: list = field(default_factory=list)   # empty = any
    summary: str = ""


@dataclass
class RankedJob:
    job: JobPosting
    total: float
    factors: dict                  # factor name -> 0..1 score
    explanation: list              # grounded strings built from factor scores

    def to_dict(self):
        return {"job": self.job.to_dict(), "total": round(self.total, 4),
                "factors": {k: round(v, 4) for k, v in self.factors.items()},
                "explanation": self.explanation}
