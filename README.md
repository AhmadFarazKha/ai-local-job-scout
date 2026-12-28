# AI Local Job Scout v2.0.0

**Offline-first local tech-job aggregator + physical-visit planner.**
Parse → dedupe → hard-filter → hybrid rank → explain → visit plan.
Pure Python standard library, **zero API calls, zero dependencies**, fully
deterministic: same input, same ranked output, every run.

> Honest scope: **no scraping is bundled** — you bring your own postings
> (raw text or structured records). The bundled demo set is **synthetic**:
> 21 invented postings from fictional companies in Islamabad/Rawalpindi
> areas, labelled as such, with ground-truth duplicate groups so dedupe
> quality can be measured instead of claimed.

## Quickstart

```bash
python3 demo.py                                   # measured demo + trace
python3 -m job_scout.cli                          # ranked list + explanations
python3 -m job_scout.cli --format markdown --top 5
python3 -m job_scout.cli --format json --out ranked.json
python3 -m job_scout.cli --weights skill=0.5,location=0.3,semantic=0.2
python3 -m unittest discover -s tests -v          # 19 tests
# open index.html in any browser — standalone, no external assets
```

Requires Python 3.9+. Nothing to `pip install` (see `requirements.txt`).

## Architecture

```
Ingest ─► Parse ─► Dedupe ─► Filter ─► Rank ─► Explain ─► Visit Plan
           │          │          │         │         │            │
     structured   fuzzy title  hard     skill-graph  text from  area groups,
     fields       +company     constraints + TF-IDF  factor     ordered stops,
                  +skills      first     + 6-factor  scores     time estimates
                  clustering             rerank      only
```

| Module | Responsibility |
|---|---|
| `job_scout/parser.py` | Free-text posting → title/company/area/skills/salary/seniority/work-model |
| `job_scout/taxonomy.py` | Skill synonyms (ReactJS→react, Postgres→sql…) + one-hop skill graph |
| `job_scout/dedupe.py` | Fuzzy clustering; richest copy kept; precision/recall vs labels |
| `job_scout/tfidf.py` | Stdlib TF-IDF + cosine semantic similarity |
| `job_scout/ranking.py` | Hard filters, then weighted 6-factor reranking + grounded explanations |
| `job_scout/visit.py` | Area grouping, nearest-neighbour route, distance/time estimates |
| `job_scout/exporters.py` | JSON / CSV / Markdown export |
| `job_scout/pipeline.py` | Agentic pipeline with visible per-stage trace |
| `job_scout/cli.py` | Command-line interface |
| `index.html` | Standalone colorful UI, EN/UR/AR/ZH switcher, interactive ranking demo |

Design basis: [`docs/RESEARCH.md`](docs/RESEARCH.md) — structured parsing,
dedupe before ranking, hard constraints before ranking, hybrid
lexical+semantic+skill-graph retrieval, deterministic multi-factor
reranking with adjustable weights, explanations grounded in precomputed
factor scores (never inflated).

## Measured results (real run, synthetic labelled set)

`python3 demo.py` on the bundled 21-posting synthetic set
(4 duplicate groups, 6 true duplicate pairs), demo profile =
senior AI engineer, 7 yrs, Python/FastAPI/RAG/LLM/CV/React/Docker/SQL/Git,
preferred G-11/F-10/Blue Area, salary floor PKR 250,000:

| Metric | Measured |
|---|---|
| Postings in → after dedupe → after hard filter | 21 → 16 → 13 |
| Dedupe precision (pairwise) | **1.0000** (6 predicted pairs, 6 correct) |
| Dedupe recall (pairwise) | **1.0000** (6 of 6 true pairs found) |
| Dedupe F1 | **1.0000** |
| Hard-filter rejections | 3 (2 salary floor, 1 seniority) with stated reasons |
| Top-1 relevance | **HIT** — Generative AI Engineer (synthetic), score 0.901 |
| Visit plan | 6 stops, ~27.0 km, ~268 min across 5 areas |
| Runtime | ~0.013 s for the full pipeline (stdlib only) |
| Unit tests | 19 passing |

Top 5 from that run:

| # | Role (synthetic) | Area | Score | Skill match |
|---|---|---|---|---|
| 1 | Generative AI Engineer — PromptWorks Studio | Blue Area | 0.901 | 100% |
| 2 | Senior AI Engineer — NorthPeak Labs | G-11 | 0.881 | 100% |
| 3 | Computer Vision Engineer — VisionWorks PK | Saddar | 0.741 | 88% |
| 4 | Senior Backend Engineer (Django) — ApiForge | E-11 (remote) | 0.690 | 70% |
| 5 | React Frontend Developer — PixelForge Studio | F-10 | 0.687 | 75% |

Caveat, stated plainly: the labelled set is small and synthetic, so
precision/recall of 1.0 shows the mechanism works on known duplicates —
it is not a claim about arbitrary real-world posting feeds.

## Bring your own postings

```python
from job_scout import Pipeline, CandidateProfile

profile = CandidateProfile(
    skills=["Python", "FastAPI", "RAG"], years_experience=7,
    preferred_areas=["G-11", "Blue Area"], min_salary=250000,
    work_models=["hybrid", "onsite"], seniorities=["senior", "lead"],
    summary="Senior AI engineer building RAG agents with FastAPI.")

result = Pipeline().run([], profile, raw_texts=[
    "Senior AI Engineer at Example Labs, G-11 Islamabad. Hybrid. "
    "Python, FastAPI, RAG, LLM. Salary PKR 300k-420k.",
    # ... paste postings you collected yourself
])
for r in result["ranked"]:
    print(r.total, r.job.title, r.explanation)
print(result["visit_plan"])
```

## Interactive page

`index.html` is a single standalone file (no external assets): colorful
light UI, language switcher **English | Urdu | Arabic | Chinese** (one
language at a time, RTL for Urdu/Arabic, choice persisted in
`localStorage`), and an interactive ranking demo — drag the factor-weight
sliders and the synthetic job list re-ranks live in JavaScript using the
same factor model as the Python engine.

## Honest limits

- **No scraping bundled**, by design: postings are user-supplied. Respect
  each source's terms when collecting your own.
- TF-IDF is lexical-semantic, not embedding-semantic; synonym coverage
  comes from the taxonomy, which you can extend.
- Visit-plan distances are approximate area-offset planning estimates,
  not geocoding or live traffic. Confirm addresses before travelling.
- "Company" factor measures posting completeness only — never a rating of
  any real company. All demo companies are fictional.

## Roadmap

- Optional embeddings backend (local model) behind the same factor interface
- CSV/JSON posting importers + saved candidate profiles
- Larger labelled dedupe benchmark; blocking for 10k+ posting corpora
- Calendar export (.ics) for the visit plan
- More city area packs beyond Islamabad/Rawalpindi

## License

MIT — see [`LICENSE`](LICENSE). Changelog: [`CHANGELOG.md`](CHANGELOG.md).
