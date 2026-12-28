"""Unit tests — run: python3 -m unittest discover -s tests -v"""
import json
import unittest

from job_scout.dedupe import dedupe, dedupe_metrics, pair_score
from job_scout.exporters import to_csv, to_json, to_markdown
from job_scout.models import CandidateProfile, JobPosting
from job_scout.parser import parse_posting
from job_scout.pipeline import Pipeline
from job_scout.ranking import hard_filter, rank
from job_scout.sample_data import EXPECTED_TOP1_IDS, demo_jobs, demo_profile
from job_scout.taxonomy import canonical, expand, skill_match
from job_scout.tfidf import TfidfIndex
from job_scout.visit import plan_visits


def job(**kw):
    kw.setdefault("id", "x1")
    kw.setdefault("title", "Python Developer")
    kw.setdefault("company", "Acme Labs")
    return JobPosting(**kw)


class TestTaxonomy(unittest.TestCase):
    def test_alias_canonicalises(self):
        self.assertEqual(canonical("ReactJS"), "react")
        self.assertEqual(canonical("ML"), "machine learning")
        self.assertEqual(canonical("PostgreSQL"), "sql")

    def test_expand_discounts_neighbours(self):
        expanded = expand(["React"])
        self.assertEqual(expanded["react"], 1.0)
        self.assertLess(expanded["javascript"], 1.0)

    def test_skill_match_exact_beats_neighbour(self):
        exact = skill_match(["React", "JavaScript"], ["React", "JavaScript"])
        neighbour = skill_match(["React"], ["React", "JavaScript"])
        self.assertEqual(exact, 1.0)
        self.assertLess(neighbour, exact)
        self.assertGreater(neighbour, 0.5)

    def test_skill_match_no_skills_neutral(self):
        self.assertEqual(skill_match(["Python"], []), 0.5)


class TestParser(unittest.TestCase):
    def test_parse_full_posting(self):
        p = parse_posting("Senior AI Engineer at NorthPeak Labs, G-11 Islamabad. "
                          "Hybrid role. Python, FastAPI, RAG and LLM. "
                          "Salary PKR 300k-420k per month.")
        self.assertEqual(p.title, "Senior AI Engineer")
        self.assertEqual(p.company, "NorthPeak Labs")
        self.assertEqual(p.area, "G-11")
        self.assertEqual(p.seniority, "senior")
        self.assertEqual(p.work_model, "hybrid")
        self.assertEqual((p.salary_min, p.salary_max), (300000, 420000))
        self.assertIn("python", p.skills)
        self.assertIn("rag", p.skills)

    def test_parse_remote_junior(self):
        p = parse_posting("Junior Flutter Developer at AppNest, remote. Flutter and Git.")
        self.assertEqual(p.seniority, "junior")
        self.assertEqual(p.work_model, "remote")
        self.assertIn("flutter", p.skills)

    def test_parse_missing_fields_stay_empty(self):
        p = parse_posting("Mystery role somewhere")
        self.assertIsNone(p.salary_max)
        self.assertEqual(p.seniority, "")


class TestDedupe(unittest.TestCase):
    def test_duplicate_pair_scores_high(self):
        a = job(id="1", skills=["Python", "FastAPI"])
        b = job(id="2", title="Python Developer (FastAPI)", skills=["Python", "FastAPI", "Docker"])
        self.assertGreaterEqual(pair_score(a, b), 0.78)

    def test_distinct_roles_not_merged(self):
        a = job(id="1", skills=["Python"])
        b = job(id="2", title="Flutter Mobile Developer", company="Other Co",
                skills=["Flutter"])
        kept, clusters = dedupe([a, b])
        self.assertEqual(len(kept), 2)
        self.assertEqual(len(clusters), 2)

    def test_demo_dedupe_metrics(self):
        jobs = demo_jobs()
        kept, clusters = dedupe(jobs)
        metrics = dedupe_metrics(jobs, clusters)
        self.assertGreaterEqual(metrics["precision"], 0.8)
        self.assertGreaterEqual(metrics["recall"], 0.8)
        self.assertLess(len(kept), len(jobs))


class TestRanking(unittest.TestCase):
    def test_hard_filter_salary_floor(self):
        profile = CandidateProfile(min_salary=250000)
        kept, rejected = hard_filter([job(salary_max=130000), job(id="x2", salary_max=400000)], profile)
        self.assertEqual([j.id for j in kept], ["x2"])
        self.assertEqual(len(rejected), 1)

    def test_hard_filter_work_model(self):
        profile = CandidateProfile(work_models=["remote"])
        kept, rejected = hard_filter([job(work_model="onsite")], profile)
        self.assertEqual(kept, [])
        self.assertIn("work model", rejected[0][1])

    def test_rank_orders_by_fit_and_explains(self):
        profile = demo_profile()
        ranked = rank([j for j in demo_jobs() if j.id in ("a1", "e2", "e7")], profile)
        self.assertEqual(ranked[0].job.id, "a1")
        self.assertTrue(all(0.0 <= v <= 1.0 for v in ranked[0].factors.values()))
        self.assertEqual(len(ranked[0].explanation), 6)

    def test_custom_weights_change_order(self):
        profile = CandidateProfile(skills=["Python"], preferred_areas=["G-11"])
        near = job(id="near", area="G-11", skills=["Flutter"], description="x" * 90)
        skilled = job(id="skilled", area="Saddar", skills=["Python"], description="x" * 90)
        by_skill = rank([near, skilled], profile, weights={"skill": 1.0, "semantic": 0,
                        "experience": 0, "location": 0, "salary": 0, "company": 0})
        by_place = rank([near, skilled], profile, weights={"skill": 0, "semantic": 0,
                        "experience": 0, "location": 1.0, "salary": 0, "company": 0})
        self.assertEqual(by_skill[0].job.id, "skilled")
        self.assertEqual(by_place[0].job.id, "near")


class TestTfidfVisitExportPipeline(unittest.TestCase):
    def test_tfidf_similarity(self):
        index = TfidfIndex(["python fastapi rag llm", "flutter android mobile"])
        self.assertGreater(index.similarity("python rag", 0),
                           index.similarity("python rag", 1))

    def test_visit_plan_skips_remote_and_orders(self):
        result = Pipeline().run(demo_jobs(), demo_profile())
        plan = result["visit_plan"]
        self.assertTrue(plan["stops"])
        self.assertEqual([s["order"] for s in plan["stops"]],
                         list(range(1, len(plan["stops"]) + 1)))
        self.assertGreater(plan["total_minutes"], 0)

    def test_exports(self):
        result = Pipeline().run(demo_jobs(), demo_profile())
        ranked = result["ranked"][:3]
        payload = json.loads(to_json(ranked, result["visit_plan"]))
        self.assertEqual(len(payload["ranked"]), 3)
        self.assertIn("visit_plan", payload)
        self.assertIn("rank,id,title", to_csv(ranked))
        self.assertIn("## Visit plan", to_markdown(ranked, result["visit_plan"]))

    def test_pipeline_trace_and_top1(self):
        pipe = Pipeline()
        result = pipe.run(demo_jobs(), demo_profile())
        stages = [e["stage"] for e in result["trace"]]
        self.assertEqual(stages, ["Ingest", "Parse", "Dedupe", "Filter",
                                  "Rank", "Explain", "Visit Plan"])
        self.assertIn(result["ranked"][0].job.id, EXPECTED_TOP1_IDS)
        self.assertGreater(result["runtime_seconds"], 0)

    def test_pipeline_parses_raw_texts(self):
        pipe = Pipeline()
        result = pipe.run([], demo_profile(),
                          raw_texts=["Senior Python Developer at Acme Labs, G-11 "
                                     "Islamabad, hybrid. Python and FastAPI. "
                                     "PKR 300k-400k."])
        self.assertEqual(len(result["ranked"]), 1)
        self.assertEqual(result["ranked"][0].job.area, "G-11")


if __name__ == "__main__":
    unittest.main()
