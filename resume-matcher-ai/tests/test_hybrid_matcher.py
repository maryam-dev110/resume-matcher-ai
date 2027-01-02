import pytest
from src.matcher.ranking.hybrid_matcher import score_candidate_job, load_config

@pytest.fixture
def config():
    return load_config()

def test_perfect_match_bounds(config):
    cand = {"skills": ["python", "fastapi", "sql", "docker"], "resume_text": "Built FastAPI REST APIs with SQL and Docker", "years_experience": 3}
    job = {"required_skills": ["python", "fastapi", "sql"], "preferred_skills": ["docker"], "description": "FastAPI REST APIs with SQL and Docker", "min_years_experience": 2}
    res = score_candidate_job(cand, job, config)
    assert 0.0 <= res["score"] <= 100.0
    assert res["score"] >= 95.0
    assert res["cap_applied"] is False

def test_mandatory_skill_cap_enforced(config):
    cand = {"skills": ["docker", "kubernetes", "aws"], "resume_text": "Senior backend cloud engineer docker kubernetes aws", "years_experience": 8}
    job = {"required_skills": ["python", "fastapi", "postgresql"], "preferred_skills": ["docker", "kubernetes", "aws"], "description": "Senior backend cloud engineer docker kubernetes aws", "min_years_experience": 2}
    res = score_candidate_job(cand, job, config)
    assert res["cap_applied"] is True
    assert res["score"] <= 55.0

def test_zero_match_lower_bound(config):
    cand = {"skills": [], "resume_text": "", "years_experience": 0}
    job = {"required_skills": ["python", "sql"], "preferred_skills": ["docker"], "description": "Python SQL Engineer", "min_years_experience": 3}
    res = score_candidate_job(cand, job, config)
    assert res["score"] == 0.0
