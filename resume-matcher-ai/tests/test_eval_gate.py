import math
import pytest
from src.matcher.ranking.hybrid_matcher import score_candidate_job, load_config

def compute_dcg_at_k(relevances, k):
    dcg = 0.0
    for rank, rel in enumerate(relevances[:k], start=1):
        dcg += ((2 ** rel) - 1) / math.log2(rank + 1)
    return dcg

def compute_ndcg_at_k(relevances, k=10):
    dcg = compute_dcg_at_k(relevances, k)
    ideal_relevances = sorted(relevances, reverse=True)
    idcg = compute_dcg_at_k(ideal_relevances, k)
    return round(dcg / idcg, 4) if idcg > 0 else 0.0

def compute_precision_at_k(relevances, k=5, threshold=2):
    top_k = relevances[:k]
    if not top_k:
        return 0.0
    relevant_count = sum(1 for r in top_k if r >= threshold)
    return round(relevant_count / len(top_k), 4)

@pytest.fixture
def config():
    return load_config()

def test_ndcg_at_10_and_precision_at_5_gate(config):
    job = {
        "required_skills": ["python", "fastapi", "sql"],
        "preferred_skills": ["docker", "pytest"],
        "description": "Junior Python FastAPI SQL backend developer with Docker",
        "min_years_experience": 1.0,
    }

    golden_candidates = [
        ({"skills": ["python", "fastapi", "sql", "docker", "pytest"], "resume_text": "Python FastAPI SQL Docker Pytest REST API", "years_experience": 2}, 3),
        ({"skills": ["python", "fastapi", "sql", "docker"], "resume_text": "Python FastAPI SQL Docker developer", "years_experience": 2}, 3),
        ({"skills": ["python", "fastapi", "sql"], "resume_text": "Python FastAPI SQL backend engineer", "years_experience": 1}, 3),
        ({"skills": ["python", "sql", "docker"], "resume_text": "Python Flask SQL Docker web developer", "years_experience": 2}, 2),
        ({"skills": ["python", "sql"], "resume_text": "Python Django SQL API developer", "years_experience": 1}, 2),
        ({"skills": ["python"], "resume_text": "Python pandas numpy data analysis", "years_experience": 1}, 1),
        ({"skills": ["sql"], "resume_text": "SQL business analyst reporting", "years_experience": 2}, 1),
        ({"skills": ["java", "spring-boot"], "resume_text": "Backend Engineer Java Spring Boot Oracle", "years_experience": 3}, 0),
        ({"skills": ["react", "css"], "resume_text": "Frontend UI developer React HTML CSS", "years_experience": 2}, 0),
        ({"skills": [], "resume_text": "Google Sheets and good leadership skills", "years_experience": 1}, 0),
    ]

    scored = []
    for cand, human_rel in golden_candidates:
        res = score_candidate_job(cand, job, config)
        scored.append((res["score"], human_rel))

    scored.sort(key=lambda x: x[0], reverse=True)
    ranked_relevances = [rel for _, rel in scored]

    ndcg_10 = compute_ndcg_at_10(ranked_relevances, k=10)
    prec_5 = compute_precision_at_k(ranked_relevances, k=5, threshold=2)

    assert ndcg_10 >= 0.80, f"NDCG@10 regression: {ndcg_10} < 0.80"
    assert prec_5 >= 0.75, f"Precision@5 regression: {prec_5} < 0.75"

def test_dcg_perfect_ordering_equals_one():
    assert compute_ndcg_at_k([3, 3, 2, 1, 0], k=5) == 1.0

def test_dcg_zero_relevance_returns_zero():
    assert compute_ndcg_at_k([0, 0, 0], k=3) == 0.0
