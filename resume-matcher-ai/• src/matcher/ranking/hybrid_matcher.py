import json
import os
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

DEFAULT_CONFIG_PATH = os.path.join("configs", "matcher_weights.json")

def load_config(config_path: str = DEFAULT_CONFIG_PATH) -> dict:
    with open(config_path, "r", encoding="utf-8") as f:
        return json.load(f)

def compute_text_similarity(resume_text: str, job_text: str) -> float:
    if not resume_text or not resume_text.strip() or not job_text or not job_text.strip():
        return 0.0
    vectorizer = TfidfVectorizer(sublinear_tf=True, stop_words="english")
    try:
        tfidf = vectorizer.fit_transform([resume_text, job_text])
        sim = float(cosine_similarity(tfidf[0:1], tfidf[1:2])[0][0])
        return max(0.0, min(1.0, sim))
    except ValueError:
        return 0.0

def compute_experience_alignment(candidate_years: float, required_years: float) -> float:
    if required_years <= 0:
        return 1.0
    ratio = candidate_years / required_years
    return max(0.0, min(1.0, ratio))

def score_candidate_job(candidate: dict, job: dict, config: dict = None) -> dict:
    if config is None:
        config = load_config()

    weights = config["weights"]
    guardrails = config["guardrails"]

    cand_skills = set(s.lower() for s in candidate.get("skills", []))
    req_skills = [s.lower() for s in job.get("required_skills", [])]
    pref_skills = [s.lower() for s in job.get("preferred_skills", [])]

    matched_required = sorted([s for s in req_skills if s in cand_skills])
    missing_required = sorted([s for s in req_skills if s not in cand_skills])
    matched_preferred = sorted([s for s in pref_skills if s in cand_skills])

    mandatory_cov = (len(matched_required) / len(req_skills)) if req_skills else 1.0
    preferred_cov = (len(matched_preferred) / len(pref_skills)) if pref_skills else 1.0
    text_sim = compute_text_similarity(candidate.get("resume_text", ""), job.get("description", ""))
    exp_align = compute_experience_alignment(
        float(candidate.get("years_experience", 0)),
        float(job.get("min_years_experience", 0))
    )

    raw_score = (
        weights["mandatory_skill_coverage"] * mandatory_cov
        + weights["preferred_skill_coverage"] * preferred_cov
        + weights["text_similarity_cosine"] * text_sim
        + weights["experience_alignment"] * exp_align
    ) * 100.0

    cap_applied = False
    final_score = raw_score
    if mandatory_cov < guardrails["min_mandatory_coverage_threshold"]:
        if final_score > guardrails["max_score_cap"]:
            final_score = guardrails["max_score_cap"]
            cap_applied = True

    final_score = round(max(0.0, min(100.0, final_score)), 2)

    return {
        "score": final_score,
        "matched_required": matched_required,
        "missing_required": missing_required,
        "matched_preferred": matched_preferred,
        "cap_applied": cap_applied,
        "breakdown": {
            "mandatory_skill_coverage": round(mandatory_cov * 100, 2),
            "preferred_skill_coverage": round(preferred_cov * 100, 2),
            "text_similarity_cosine": round(text_sim * 100, 2),
            "experience_alignment": round(exp_align * 100, 2)
        }
    }
