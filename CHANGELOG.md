# Changelog

## v2.0.0 — Monster upgrade (local build)

Complete rewrite of the original aggregator concept into an offline-first,
zero-API, deterministic matching engine. Pure Python standard library.

### Added
- Agentic pipeline with visible trace:
  Ingest → Parse → Dedupe → Filter → Rank → Explain → Visit Plan.
- Job-posting parser: title, company, location/area, skills, salary band,
  seniority, work model from free text.
- Fuzzy deduplication (normalized title + company + skill overlap, title
  abbreviation expansion); richest copy kept; pairwise precision/recall
  measured against ground-truth labels.
- Hard-constraint filtering (work model, seniority, salary floor) applied
  before ranking, with per-job rejection reasons.
- Hybrid ranking: skill taxonomy with synonyms + one-hop skill-graph
  expansion, TF-IDF semantic similarity, and deterministic multi-factor
  reranking (skill / semantic / experience / location / salary /
  completeness) with adjustable weights.
- Explanations generated only from precomputed factor scores.
- Physical-visit route planner: area grouping, nearest-neighbour stop
  ordering, distance/time estimates.
- Export to JSON, CSV and Markdown; CLI with `--format`, `--top`,
  `--weights`, `--out`.
- Synthetic, labelled demo set (21 postings incl. 4 duplicate groups) with
  measured dedupe precision/recall, top-1 relevance and runtime.
- Standalone `index.html` (no external assets): colorful light UI,
  English | Urdu | Arabic | Chinese language switcher (one language at a
  time, RTL for Urdu/Arabic, choice persisted), interactive weight-slider
  ranking demo in JavaScript.
- 19 unit tests; `docs/RESEARCH.md` design basis.

### Notes
- No scraping bundled: bring your own postings. Demo companies are fictional.
- Zero third-party dependencies (`requirements.txt` documents this).
