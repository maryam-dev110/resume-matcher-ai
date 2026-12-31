from fastapi.testclient import TestClient
from src.matcher.api.app import app

def test_healthz():
    with TestClient(app) as client:
        res = client.get("/healthz")
        assert res.status_code == 200
        assert res.json() == {"status": "ok", "model_version": "hybrid-v1.0"}

def test_valid_match():
    with TestClient(app) as client:
        payload = {
            "candidate_resume": "BSCS grad skilled in Python, SQL, FastAPI, Git.",
            "candidate_years_exp": 1.5,
            "job_title": "Junior AI Engineer",
            "required_skills": ["python", "fastapi", "sql", "docker"],
            "preferred_skills": ["pytest", "redis"]
        }
        res = client.post("/api/v1/match", json=payload)
        assert res.status_code == 200
        data = res.json()
        assert data["matched_required"] == ["fastapi", "python", "sql"]
        assert data["missing_required"] == ["docker"]
        assert data["model_version"] == "hybrid-v1.0"
        assert "request_id" in data

def test_invalid_payload_422():
    with TestClient(app) as client:
        res = client.post("/api/v1/match", json={"job_title": "AI Engineer"})
        assert res.status_code == 422

def test_oversized_text_and_skills_422():
    with TestClient(app) as client:
        huge_text = "python " * 10000
        res_text = client.post("/api/v1/match", json={
            "candidate_resume": huge_text,
            "job_title": "Engineer",
            "required_skills": ["python"]
        })
        assert res_text.status_code == 422

        too_many_skills = [f"skill_{i}" for i in range(105)]
        res_skills = client.post("/api/v1/match", json={
            "candidate_resume": "Python developer",
            "job_title": "Engineer",
            "required_skills": too_many_skills
        })
        assert res_skills.status_code == 422
