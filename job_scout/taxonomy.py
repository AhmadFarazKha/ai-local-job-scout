"""Skill taxonomy with synonyms + graph expansion.

Canonical skill -> aliases. Expansion walks one hop: a candidate skill also
matches its canonical neighbours (e.g. 'react' -> 'javascript' family via
'frontend'), with a discounted weight so exact matches always win.
"""
from __future__ import annotations

SYNONYMS = {
    "python": ["py", "python3"],
    "javascript": ["js", "ecmascript", "es6"],
    "typescript": ["ts"],
    "react": ["reactjs", "react.js"],
    "node": ["nodejs", "node.js"],
    "fastapi": ["fast api"],
    "django": ["django rest", "drf"],
    "laravel": ["php laravel"],
    "php": ["php8"],
    "machine learning": ["ml", "machine-learning"],
    "deep learning": ["dl", "neural networks"],
    "computer vision": ["cv", "opencv", "yolo"],
    "nlp": ["natural language processing", "text mining"],
    "llm": ["large language models", "genai", "generative ai"],
    "rag": ["retrieval augmented generation", "retrieval-augmented generation"],
    "sql": ["mysql", "postgresql", "postgres", "sqlite"],
    "docker": ["containers", "containerization"],
    "kubernetes": ["k8s"],
    "aws": ["amazon web services"],
    "rest api": ["rest", "restful", "api development"],
    "git": ["github", "gitlab", "version control"],
    "flutter": ["dart"],
    "android": ["kotlin", "java android"],
    "data analysis": ["pandas", "numpy", "data analytics"],
    "ci/cd": ["cicd", "continuous integration"],
}

# One-hop family graph (canonical -> related canonicals).
GRAPH = {
    "react": ["javascript", "typescript"],
    "node": ["javascript"],
    "typescript": ["javascript"],
    "fastapi": ["python", "rest api"],
    "django": ["python", "rest api"],
    "laravel": ["php", "rest api"],
    "machine learning": ["python", "data analysis"],
    "deep learning": ["machine learning", "python"],
    "computer vision": ["deep learning", "python"],
    "nlp": ["machine learning", "llm"],
    "llm": ["nlp", "rag"],
    "rag": ["llm", "python"],
    "docker": ["ci/cd", "kubernetes"],
    "kubernetes": ["docker", "aws"],
    "flutter": ["android"],
}

_ALIAS_TO_CANON = {}
for _canon, _aliases in SYNONYMS.items():
    _ALIAS_TO_CANON[_canon] = _canon
    for _a in _aliases:
        _ALIAS_TO_CANON[_a] = _canon


def canonical(skill: str) -> str:
    s = " ".join(str(skill).strip().lower().split())
    return _ALIAS_TO_CANON.get(s, s)


def canonical_set(skills) -> set:
    return {canonical(s) for s in skills if str(s).strip()}


def expand(skills, neighbour_weight: float = 0.5) -> dict:
    """Return {canonical_skill: weight}; exact=1.0, graph neighbour discounted."""
    out = {}
    for s in canonical_set(skills):
        out[s] = 1.0
    for s in list(out):
        for nb in GRAPH.get(s, []):
            out[nb] = max(out.get(nb, 0.0), neighbour_weight)
    return out


def skill_match(candidate_skills, job_skills) -> float:
    """Weighted recall of job skills covered by candidate (0..1)."""
    job = canonical_set(job_skills)
    if not job:
        return 0.5  # neutral: posting lists no skills
    cand = expand(candidate_skills)
    return sum(cand.get(s, 0.0) for s in job) / len(job)
