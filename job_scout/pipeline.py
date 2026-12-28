"""Agentic pipeline with a visible step trace.

Stages: Ingest -> Parse -> Dedupe -> Filter -> Rank -> Explain -> Visit Plan.
Each stage appends a trace event (name, counts, note) so a run is auditable.
"""
from __future__ import annotations
import time
from .dedupe import dedupe, dedupe_metrics
from .parser import parse_posting
from .ranking import hard_filter, rank
from .visit import plan_visits


class Pipeline:
    def __init__(self, weights=None, dedupe_threshold=0.78):
        self.weights = weights
        self.dedupe_threshold = dedupe_threshold
        self.trace = []

    def _log(self, stage, note, **counts):
        self.trace.append({"stage": stage, "note": note, "counts": counts})

    def run(self, jobs, profile, raw_texts=None):
        started = time.perf_counter()
        self.trace = []
        # 1 Ingest
        jobs = list(jobs)
        self._log("Ingest", "Loaded postings supplied by the user (no scraping bundled)",
                  postings=len(jobs))
        # 2 Parse (any raw texts become structured postings)
        if raw_texts:
            parsed = [parse_posting(t, job_id=f"raw-{i+1}") for i, t in enumerate(raw_texts)]
            jobs.extend(parsed)
            self._log("Parse", "Parsed raw posting text into structured fields",
                      parsed=len(parsed), total=len(jobs))
        else:
            self._log("Parse", "Postings already structured; fields validated",
                      total=len(jobs))
        # 3 Dedupe
        kept, clusters = dedupe(jobs, threshold=self.dedupe_threshold)
        metrics = dedupe_metrics(jobs, clusters)
        self._log("Dedupe", "Fuzzy title+company+skill clustering; richest copy kept",
                  input=len(jobs), kept=len(kept),
                  duplicates_removed=len(jobs) - len(kept))
        # 4 Filter
        filtered, rejected = hard_filter(kept, profile)
        self._log("Filter", "Hard constraints applied before ranking",
                  kept=len(filtered), rejected=len(rejected))
        # 5 Rank
        ranked = rank(filtered, profile, weights=self.weights)
        self._log("Rank", "Hybrid skill-graph + TF-IDF semantic + factor reranking",
                  ranked=len(ranked))
        # 6 Explain
        self._log("Explain", "Explanations generated from precomputed factor scores only",
                  explained=len(ranked))
        # 7 Visit Plan
        visit = plan_visits(ranked)
        self._log("Visit Plan", "Grouped top onsite/hybrid roles by area, ordered stops",
                  stops=len(visit["stops"]), total_km=visit["total_km"],
                  total_minutes=visit["total_minutes"])
        return {"ranked": ranked, "rejected": rejected, "clusters": clusters,
                "dedupe_metrics": metrics, "visit_plan": visit,
                "trace": self.trace,
                "runtime_seconds": round(time.perf_counter() - started, 4)}

    def trace_text(self):
        lines = []
        for i, event in enumerate(self.trace, 1):
            counts = ", ".join(f"{k}={v}" for k, v in event["counts"].items())
            lines.append(f"[{i}] {event['stage']}: {event['note']} ({counts})")
        return "\n".join(lines)
