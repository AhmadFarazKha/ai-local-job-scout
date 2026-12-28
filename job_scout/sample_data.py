"""Synthetic, labelled demo data. Every company here is fictional and every
posting is invented for offline demonstration — no real listings, no scraping.
dup_group labels are ground truth used only to measure dedupe quality.
"""
from .models import JobPosting, CandidateProfile


def demo_profile() -> CandidateProfile:
    return CandidateProfile(
        name="Demo Candidate (synthetic)",
        skills=["Python", "FastAPI", "RAG", "LLM", "Computer Vision",
                "React", "Docker", "SQL", "Git"],
        years_experience=7,
        preferred_areas=["G-11", "F-10", "Blue Area", "Islamabad"],
        min_salary=250000,
        work_models=["onsite", "hybrid", "remote"],
        seniorities=["senior", "lead", "mid"],
        summary="Senior full-stack AI engineer building RAG agents, LLM "
                 "applications, computer vision systems and FastAPI services "
                 "with React frontends.",
    )


def _j(**kw):
    kw.setdefault("source", "synthetic-demo")
    return JobPosting(**kw)


def demo_jobs():
    return [
        # --- duplicate group A: same role posted three ways ---
        _j(id="a1", title="Senior AI Engineer", company="NorthPeak Labs",
           location="Islamabad", area="G-11", seniority="senior", work_model="hybrid",
           skills=["Python", "FastAPI", "RAG", "LLM", "Docker"],
           salary_min=300000, salary_max=420000, dup_group="A",
           description="Senior AI Engineer at NorthPeak Labs, G-11 Islamabad. "
                       "Build RAG and LLM agent systems with Python and FastAPI. "
                       "Hybrid role, PKR 300k-420k per month."),
        _j(id="a2", title="Sr. AI Engineer (RAG/LLM)", company="NorthPeak Labs",
           location="Islamabad", area="G-11", seniority="senior", work_model="hybrid",
           skills=["Python", "FastAPI", "RAG", "LLM"],
           salary_min=300000, salary_max=400000, dup_group="A",
           description="Urgent hiring: Sr. AI Engineer at NorthPeak Labs G-11. "
                       "Python, FastAPI, RAG, LLM experience required."),
        _j(id="a3", title="Senior AI Engineer - RAG", company="NorthPeak Labs (Pvt) Ltd",
           location="Islamabad", area="G-11", seniority="senior", work_model="onsite",
           skills=["Python", "RAG", "LLM", "Docker", "SQL"],
           salary_max=420000, dup_group="A",
           description="Senior AI Engineer - RAG wanted at NorthPeak Labs, G-11 "
                       "Islamabad, onsite. Python and Docker a plus."),
        # --- duplicate group B ---
        _j(id="b1", title="React Frontend Developer", company="PixelForge Studio",
           location="Islamabad", area="F-10", seniority="mid", work_model="onsite",
           skills=["React", "JavaScript", "TypeScript", "Git"],
           salary_min=180000, salary_max=260000, dup_group="B",
           description="React Frontend Developer at PixelForge Studio, F-10 "
                       "Islamabad, onsite. React, TypeScript and Git daily."),
        _j(id="b2", title="Frontend Developer (React)", company="PixelForge Studio",
           location="Islamabad", area="F-10", seniority="mid", work_model="onsite",
           skills=["React", "JavaScript", "Git"],
           salary_max=250000, dup_group="B",
           description="Frontend Developer (React) required at PixelForge Studio "
                       "F-10. JavaScript and React skills essential."),
        # --- duplicate group C ---
        _j(id="c1", title="Computer Vision Engineer", company="VisionWorks PK",
           location="Rawalpindi", area="Saddar", seniority="senior", work_model="onsite",
           skills=["Python", "Computer Vision", "Deep Learning", "Docker"],
           salary_min=280000, salary_max=380000, dup_group="C",
           description="Computer Vision Engineer at VisionWorks PK, Saddar "
                       "Rawalpindi, onsite. Python, OpenCV/YOLO and deep "
                       "learning for camera analytics."),
        _j(id="c2", title="CV Engineer - Vision Systems", company="VisionWorks PK",
           location="Rawalpindi", area="Saddar", seniority="senior", work_model="onsite",
           skills=["Python", "Computer Vision", "Deep Learning"],
           salary_max=370000, dup_group="C",
           description="CV Engineer for vision systems at VisionWorks PK Saddar. "
                       "Computer vision and Python background needed."),
        # --- duplicate group D ---
        _j(id="d1", title="Laravel Backend Developer", company="WebCraft Solutions",
           location="Islamabad", area="Blue Area", seniority="mid", work_model="hybrid",
           skills=["Laravel", "PHP", "SQL", "REST API"],
           salary_min=200000, salary_max=300000, dup_group="D",
           description="Laravel Backend Developer at WebCraft Solutions, Blue "
                       "Area Islamabad, hybrid. PHP, Laravel, MySQL, REST APIs."),
        _j(id="d2", title="Backend Developer - Laravel", company="WebCraft Solutions",
           location="Islamabad", area="Blue Area", seniority="mid", work_model="hybrid",
           skills=["Laravel", "PHP", "SQL"],
           salary_max=290000, dup_group="D",
           description="Backend Developer - Laravel at WebCraft Solutions Blue "
                       "Area. Laravel and PHP experience required."),
        # --- distinct roles ---
        _j(id="e1", title="Lead Machine Learning Engineer", company="DataNest AI",
           location="Islamabad", area="F-10", seniority="lead", work_model="hybrid",
           skills=["Python", "Machine Learning", "Deep Learning", "Docker", "AWS"],
           salary_min=400000, salary_max=550000,
           description="Lead Machine Learning Engineer at DataNest AI, F-10 "
                       "Islamabad, hybrid. Own ML platform, mentor team, "
                       "Python and AWS in production."),
        _j(id="e2", title="Flutter Mobile Developer", company="AppNest Mobile",
           location="Rawalpindi", area="Satellite Town", seniority="mid",
           work_model="onsite", skills=["Flutter", "Android", "Git"],
           salary_min=170000, salary_max=240000,
           description="Flutter Mobile Developer at AppNest Mobile, Satellite "
                       "Town Rawalpindi, onsite. Ship Android apps with Flutter."),
        _j(id="e3", title="DevOps Engineer", company="CloudBridge Systems",
           location="Islamabad", area="I-9", seniority="senior", work_model="hybrid",
           skills=["Docker", "Kubernetes", "AWS", "CI/CD"],
           salary_min=320000, salary_max=450000,
           description="DevOps Engineer at CloudBridge Systems, I-9 Islamabad, "
                       "hybrid. Kubernetes, Docker, AWS and CI/CD pipelines."),
        _j(id="e4", title="Junior Python Developer", company="CodeSprout",
           location="Islamabad", area="G-9", seniority="junior", work_model="onsite",
           skills=["Python", "SQL", "Git"],
           salary_min=90000, salary_max=130000,
           description="Junior Python Developer at CodeSprout, G-9 Islamabad, "
                       "onsite. Fresh graduates welcome, Python basics needed."),
        _j(id="e5", title="NLP Research Engineer", company="LinguaLab Research",
           location="Islamabad", area="F-7", seniority="senior", work_model="remote",
           skills=["Python", "NLP", "LLM", "Machine Learning"],
           salary_min=350000, salary_max=500000,
           description="NLP Research Engineer at LinguaLab Research, remote. "
                       "Urdu NLP, LLM fine-tuning and evaluation research."),
        _j(id="e6", title="Full Stack Developer (Node/React)", company="Stackline IO",
           location="Islamabad", area="I-8", seniority="mid", work_model="hybrid",
           skills=["Node", "React", "TypeScript", "SQL"],
           salary_min=220000, salary_max=320000,
           description="Full Stack Developer at Stackline IO, I-8 Islamabad, "
                       "hybrid. Node, React and TypeScript product work."),
        _j(id="e7", title="Data Analyst", company="InsightGrid Analytics",
           location="Rawalpindi", area="Commercial Market", seniority="mid",
           work_model="onsite", skills=["SQL", "Data Analysis", "Python"],
           salary_min=150000, salary_max=210000,
           description="Data Analyst at InsightGrid Analytics, Commercial "
                       "Market Rawalpindi, onsite. SQL dashboards and pandas."),
        _j(id="e8", title="Android Developer (Kotlin)", company="DroidWorks",
           location="Islamabad", area="G-10", seniority="senior", work_model="onsite",
           skills=["Android", "Git", "REST API"],
           salary_min=260000, salary_max=360000,
           description="Android Developer at DroidWorks, G-10 Islamabad, "
                       "onsite. Kotlin apps consuming REST APIs."),
        _j(id="e9", title="AI Product Manager", company="NorthPeak Labs",
           location="Islamabad", area="G-11", seniority="senior", work_model="hybrid",
           skills=["LLM", "Data Analysis"],
           salary_min=380000, salary_max=520000,
           description="AI Product Manager at NorthPeak Labs, G-11 Islamabad, "
                       "hybrid. Roadmap for LLM products, analytics driven."),
        _j(id="e10", title="QA Automation Engineer", company="TestPilot QA",
           location="Rawalpindi", area="Chaklala", seniority="mid", work_model="onsite",
           skills=["Python", "CI/CD", "Git"],
           salary_min=180000, salary_max=260000,
           description="QA Automation Engineer at TestPilot QA, Chaklala "
                       "Rawalpindi, onsite. Python test automation and CI."),
        _j(id="e11", title="Senior Backend Engineer (Django)", company="ApiForge",
           location="Islamabad", area="E-11", seniority="senior", work_model="remote",
           skills=["Python", "Django", "PostgreSQL", "Docker", "REST API"],
           salary_min=340000, salary_max=480000,
           description="Senior Backend Engineer at ApiForge, remote. Django, "
                       "PostgreSQL and Docker for high-traffic APIs."),
        _j(id="e12", title="Generative AI Engineer", company="PromptWorks Studio",
           location="Islamabad", area="Blue Area", seniority="senior",
           work_model="hybrid",
           skills=["Python", "LLM", "RAG", "FastAPI", "React"],
           salary_min=360000, salary_max=500000,
           description="Generative AI Engineer at PromptWorks Studio, Blue "
                       "Area Islamabad, hybrid. Build LLM and RAG products "
                       "with Python, FastAPI and React."),
    ]


# Ground-truth relevance for the demo profile (synthetic judgement labels):
# the single best-fit posting id, used for the top-1 relevance measurement.
EXPECTED_TOP1_IDS = {"a1", "e12"}  # either is a correct top pick for this profile
