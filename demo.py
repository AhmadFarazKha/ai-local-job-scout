"""Measured demo on the bundled SYNTHETIC labelled set (fictional companies).

Run:  python3 demo.py
Prints the pipeline trace, dedupe precision/recall, top-1 relevance,
top-5 list with grounded explanations, visit plan, and runtime.
"""
import time

from job_scout.pipeline import Pipeline
from job_scout.sample_data import EXPECTED_TOP1_IDS, demo_jobs, demo_profile


def main():
    jobs, profile = demo_jobs(), demo_profile()
    print("=" * 72)
    print("AI LOCAL JOB SCOUT v2.0.0 — measured demo (synthetic data only)")
    print("=" * 72)
    print(f"Postings in: {len(jobs)}  |  profile: {profile.name}, "
          f"{profile.years_experience:g} yrs, skills={', '.join(profile.skills)}")
    print()
    started = time.perf_counter()
    pipe = Pipeline()
    result = pipe.run(jobs, profile)
    wall = time.perf_counter() - started

    print("Pipeline trace")
    print(pipe.trace_text())
    print()
    m = result["dedupe_metrics"]
    print("Measured dedupe quality (pairwise, vs ground-truth dup_group labels)")
    print(f"  precision={m['precision']:.4f}  recall={m['recall']:.4f}  f1={m['f1']:.4f}  "
          f"(tp={m['true_positive_pairs']}, predicted={m['predicted_pairs']}, "
          f"true={m['true_pairs']})")
    ranked = result["ranked"]
    top1 = ranked[0].job.id if ranked else "-"
    hit = top1 in EXPECTED_TOP1_IDS
    print(f"Top-1 relevance: top pick id={top1} "
          f"({ranked[0].job.title} — {ranked[0].job.company}), "
          f"expected one of {sorted(EXPECTED_TOP1_IDS)} -> {'HIT' if hit else 'MISS'}")
    print(f"Rejected by hard filters: {len(result['rejected'])} "
          f"{[(j.id, r) for j, r in result['rejected']]}")
    print()
    print("Top 5 ranked (score = weighted factor total, 0..1)")
    for i, r in enumerate(ranked[:5], 1):
        print(f"{i}. [{r.total:.3f}] {r.job.title} — {r.job.company} "
              f"({r.job.area}, {r.job.work_model}, up to PKR {r.job.salary_max:,})")
        for line in r.explanation:
            print(f"     - {line}")
    visit = result["visit_plan"]
    print()
    print(f"Visit plan: {len(visit['stops'])} stops, ~{visit['total_km']} km, "
          f"~{visit['total_minutes']} min, areas={list(visit['area_groups'])}")
    for s in visit["stops"]:
        print(f"  {s['order']}. {s['title']} — {s['company']} ({s['area']}), "
              f"leg {s['leg_km']} km / {s['travel_minutes']} min")
    print()
    print(f"Runtime: pipeline={result['runtime_seconds']}s  wall={wall:.4f}s  "
          f"({len(jobs)} postings, stdlib only, zero API calls)")


if __name__ == "__main__":
    main()
