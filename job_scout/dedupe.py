"""Fuzzy deduplication: normalized title + company + skill overlap."""
from __future__ import annotations
import re
from difflib import SequenceMatcher
from .taxonomy import canonical_set

_STOP = {"the", "a", "an", "of", "for", "and", "job", "jobs", "hiring",
         "required", "urgent", "vacancy", "position", "opportunity"}


_TITLE_EXPANSIONS = {"cv": "computer vision", "sr": "senior", "jr": "junior",
                     "ml": "machine learning", "dev": "developer",
                     "eng": "engineer", "mgr": "manager"}


def _norm(text: str) -> str:
    words = re.sub(r"[^a-z0-9 ]", " ", str(text).lower()).split()
    words = [_TITLE_EXPANSIONS.get(w, w) for w in words]
    return " ".join(w for w in words if w not in _STOP)


def _sim(a: str, b: str) -> float:
    if not a or not b:
        return 0.0
    return SequenceMatcher(None, a, b).ratio()


def pair_score(a, b) -> float:
    title = _sim(_norm(a.title), _norm(b.title))
    company = _sim(_norm(a.company), _norm(b.company)) if a.company and b.company else 0.5
    sa, sb = canonical_set(a.skills), canonical_set(b.skills)
    skill = (len(sa & sb) / len(sa | sb)) if (sa or sb) else 0.5
    return 0.5 * title + 0.3 * company + 0.2 * skill


def dedupe(jobs, threshold: float = 0.78):
    """Greedy clustering. Returns (kept_jobs, clusters) where clusters is a
    list of id-lists; the richest posting (most skills, salary known) is kept."""
    clusters, kept = [], []
    for job in jobs:
        placed = False
        for cluster in clusters:
            rep = next(j for j in jobs if j.id == cluster[0])
            if pair_score(job, rep) >= threshold:
                cluster.append(job.id)
                placed = True
                break
        if not placed:
            clusters.append([job.id])
    by_id = {j.id: j for j in jobs}
    for cluster in clusters:
        members = [by_id[i] for i in cluster]
        best = max(members, key=lambda j: (len(j.skills), j.salary_max or 0, len(j.description)))
        kept.append(best)
    return kept, clusters


def dedupe_metrics(jobs, clusters) -> dict:
    """Pairwise precision/recall against ground-truth dup_group labels."""
    pred_pairs, true_pairs = set(), set()
    for cluster in clusters:
        for i in range(len(cluster)):
            for k in range(i + 1, len(cluster)):
                pred_pairs.add(tuple(sorted((cluster[i], cluster[k]))))
    ids = [j.id for j in jobs]
    group = {j.id: j.dup_group for j in jobs}
    for i in range(len(ids)):
        for k in range(i + 1, len(ids)):
            if group[ids[i]] and group[ids[i]] == group[ids[k]]:
                true_pairs.add(tuple(sorted((ids[i], ids[k]))))
    tp = len(pred_pairs & true_pairs)
    precision = tp / len(pred_pairs) if pred_pairs else 1.0
    recall = tp / len(true_pairs) if true_pairs else 1.0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) else 0.0
    return {"precision": round(precision, 4), "recall": round(recall, 4),
            "f1": round(f1, 4), "predicted_pairs": len(pred_pairs),
            "true_pairs": len(true_pairs), "true_positive_pairs": tp}
