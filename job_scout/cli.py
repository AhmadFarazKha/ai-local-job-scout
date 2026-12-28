"""CLI: python -m job_scout.cli [--format text|json|csv|markdown] [--top N]
        [--weights skill=0.4,semantic=0.2,...] [--out FILE]
Runs on the bundled synthetic demo set. Bring your own postings via the
Python API (see README) — no scraping is bundled.
"""
from __future__ import annotations
import argparse
import sys
from .exporters import to_csv, to_json, to_markdown
from .pipeline import Pipeline
from .sample_data import demo_jobs, demo_profile


def _weights(text):
    if not text:
        return None
    out = {}
    for part in text.split(","):
        key, _, value = part.partition("=")
        out[key.strip()] = float(value)
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="ai-local-job-scout",
                                 description="Offline local tech-job aggregator and visit planner (synthetic demo data).")
    ap.add_argument("--format", choices=["text", "json", "csv", "markdown"], default="text")
    ap.add_argument("--top", type=int, default=10)
    ap.add_argument("--weights", default="", help="e.g. skill=0.4,semantic=0.2,location=0.2")
    ap.add_argument("--out", default="")
    args = ap.parse_args(argv)

    pipe = Pipeline(weights=_weights(args.weights))
    result = pipe.run(demo_jobs(), demo_profile())
    ranked = result["ranked"][: args.top]

    if args.format == "json":
        output = to_json(ranked, result["visit_plan"])
    elif args.format == "csv":
        output = to_csv(ranked)
    elif args.format == "markdown":
        output = to_markdown(ranked, result["visit_plan"])
    else:
        lines = ["AI Local Job Scout — synthetic demo run", "", pipe.trace_text(), "",
                 f"Dedupe metrics (labelled synthetic set): {result['dedupe_metrics']}",
                 f"Runtime: {result['runtime_seconds']}s", "", "Top ranked:"]
        for i, r in enumerate(ranked, 1):
            lines.append(f"{i}. [{r.total:.3f}] {r.job.title} — {r.job.company} "
                         f"({r.job.area or 'area n/a'}, {r.job.work_model})")
            lines += [f"     - {line}" for line in r.explanation]
        visit = result["visit_plan"]
        lines += ["", f"Visit plan: {len(visit['stops'])} stops, ~{visit['total_km']} km, "
                      f"~{visit['total_minutes']} min"]
        for s in visit["stops"]:
            lines.append(f"  {s['order']}. {s['title']} — {s['company']} ({s['area']})")
        output = "\n".join(lines) + "\n"

    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(output)
        print(f"Wrote {args.out}")
    else:
        sys.stdout.write(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
