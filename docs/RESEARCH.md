# Research basis — modern job matching, encoded in this build

This document records the design principles the v2 engine implements, and
where each one lives in the code. It is a synthesis of widely used practice
in job-search / recommender systems, adapted to an offline, zero-API,
deterministic Python engine.

## Principles

1. **Parse to structured fields first.** Raw posting text is converted into
   title, company, location/area, skills, salary band, seniority and work
   model before any matching happens. Matching on raw text alone hides
   exactly the fields a candidate filters on.
   → `job_scout/parser.py`

2. **Deduplicate postings before ranking.** The same role is reposted with
   title variants ("Sr. AI Engineer", "CV Engineer"), company suffixes
   ("(Pvt) Ltd") and partial skill lists. Fuzzy clustering on normalized
   title + company + skill overlap collapses these; the richest copy
   (most skills, salary known, longest text) survives.
   → `job_scout/dedupe.py` (title abbreviation expansion: cv → computer
   vision, sr → senior, ml → machine learning, …)

3. **Hard-constraint filter before ranking.** Work model, seniority band and
   salary floor are constraints, not preferences: a role that violates them
   is removed with a stated reason, never merely down-ranked into the list.
   → `job_scout/ranking.py::hard_filter`

4. **Hybrid retrieval: lexical + semantic + skill-graph.** Exact skill
   overlap alone misses synonyms (ReactJS vs React, Postgres vs SQL) and
   neighbouring skills (React implies JavaScript). The engine combines
   TF-IDF semantic similarity over posting text with a skill taxonomy
   (synonyms) and a one-hop skill graph with discounted neighbour weights,
   so exact matches always outrank inferred ones.
   → `job_scout/tfidf.py`, `job_scout/taxonomy.py`

5. **Deterministic multi-factor reranking with adjustable weights.**
   Final score is a weighted sum of independent 0–1 factors — skill,
   semantic, experience, location, salary, posting completeness — with
   user-adjustable weights, renormalized. Same input, same output, every
   run; no sampling, no hidden model.
   → `job_scout/ranking.py::rank`, CLI `--weights`

6. **Explanations grounded in precomputed factor scores.** Explanation
   text is generated only from the factor values already computed, so it
   can never inflate a match ("skill match 88%", never "perfect fit").
   Posting completeness is labelled as field completeness, never as a
   company rating.
   → `job_scout/ranking.py::_explain`

7. **Skill taxonomy with synonyms.** A canonical skill dictionary with
   aliases is the shared vocabulary between candidate profile and
   postings; both sides are canonicalised before comparison.
   → `job_scout/taxonomy.py::SYNONYMS`

8. **Physical-visit planning is a first-class output.** For local job
   hunting, the ranked list is turned into an ordered route: grouped by
   area, nearest-neighbour ordering, leg distances and time estimates —
   labelled as planning estimates, not live traffic.
   → `job_scout/visit.py`

## Honest limits of this implementation

- TF-IDF is lexical-semantic, not embedding-semantic: it will not know
  that "camera analytics" ≈ "computer vision" unless the taxonomy says so.
  An embeddings backend is on the roadmap as an optional extra.
- Dedupe is pairwise-greedy clustering; very large corpora would want
  blocking/indexing first.
- Area coordinates are approximate planning offsets, not geocoding.
- No scraping is bundled. Postings are supplied by the user; the demo set
  is synthetic and labelled as such.
