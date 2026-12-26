import json
import os
import random
from datetime import datetime, timedelta

def generate_synthetic_data(seed=42, output_dir="data/synthetic"):
    random.seed(seed)
    os.makedirs(output_dir, exist_ok=True)

    cities = ["Karachi", "Lahore", "Islamabad", "Rawalpindi", "Faisalabad"]
    messy_skills = [
        "Python", "python ", "PYTHON",
        "Node.js", "nodejs", "NodeJS",
        "SQL", "sql", "Machine Learning", "ML",
        "FastAPI", "React", "react.js", "Docker"
    ]
    job_titles = [
        "Junior AI Engineer", "Python Backend Developer",
        "Data Analyst", "ML Ops Intern", "Full Stack Developer"
    ]

    base_date = datetime(2026, 6, 1)

    # 1. Generate 300 Candidates
    candidates = []
    for i in range(1, 301):
        skills = random.sample(messy_skills, k=random.randint(3, 6))
        exp = random.randint(0, 7)
        city = random.choice(cities)
        candidates.append({
            "candidate_id": f"CAND-{i:04d}",
            "city": city,
            "years_exp": exp,
            "raw_skills": skills,
            "resume_text": f"Candidate from {city} with {exp} years experience in {', '.join(skills)}."
        })

    # 2. Generate 60 Job Postings
    jobs = []
    for j in range(1, 61):
        req_skills = random.sample(["Python", "Node.js", "SQL", "Machine Learning", "FastAPI", "React"], k=3)
        created_at = (base_date + timedelta(days=random.randint(0, 120))).isoformat()
        jobs.append({
            "job_id": f"JOB-{j:03d}",
            "title": random.choice(job_titles),
            "required_skills": req_skills,
            "created_at": created_at
        })

    # 3. Generate 1,200 Application Outcomes
    outcomes = []
    for k in range(1, 1201):
        cand = random.choice(candidates)
        job = random.choice(jobs)
        job_dt = datetime.fromisoformat(job["created_at"])
        applied_at = (job_dt + timedelta(days=random.randint(1, 60))).isoformat()
        shortlisted = 1 if random.random() < 0.25 else 0
        outcomes.append({
            "candidate_id": cand["candidate_id"],
            "job_id": job["job_id"],
            "applied_at": applied_at,
            "shortlisted": shortlisted
        })

    # Save as JSONL files
    files = {
        "candidates.jsonl": candidates,
        "jobs.jsonl": jobs,
        "outcomes.jsonl": outcomes
    }
    for filename, records in files.items():
        with open(os.path.join(output_dir, filename), "w", encoding="utf-8") as f:
            for r in records:
                f.write(json.dumps(r) + "\n")

    print(f"Generated {len(candidates)} candidates, {len(jobs)} jobs, and {len(outcomes)} outcomes in {output_dir}")

if __name__ == "__main__":
    generate_synthetic_data(seed=42)
