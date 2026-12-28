"""AI Local Job Scout v2 — offline-first local tech-job aggregator.

Parse -> dedupe -> hard-filter -> hybrid rank -> explain -> visit plan.
Pure Python standard library. No scraping bundled: bring your own postings.
"""
from .models import CandidateProfile, JobPosting, RankedJob
from .pipeline import Pipeline

__version__ = "2.0.0"
__all__ = ["CandidateProfile", "JobPosting", "RankedJob", "Pipeline", "__version__"]
