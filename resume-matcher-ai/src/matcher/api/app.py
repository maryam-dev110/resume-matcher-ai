from contextlib import asynccontextmanager
import time
import uuid
from typing import List
from fastapi import FastAPI
from pydantic import BaseModel, Field

from src.matcher.taxonomy.normalizer import extract_skills, load_taxonomy
from src.matcher.ranking.hybrid_matcher import load_config, score_candidate_job

MODEL_VERSION = "hybrid-v1.0"
APP_STATE = {}

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Load taxonomy and weights once at startup
    APP_STATE["taxonomy"] = load_taxonomy()
    APP_STATE["config"] = load_config()
    yield
    APP_STATE.clear()

app = FastAPI(
    title="Resume Matcher AI Service",
    version="1.0.0",
    lifespan=lifespan,
)

class MatchRequest(BaseModel):
    candidate_resume: str = Field(..., min_length=1, max_length=51200)  # Max 50KB text
    candidate_years_exp: float = Field(default=0.0, ge=0.0, le=60.0)
    job_title: str = Field(..., min_length=1, max_length=200)
    required_skills: List[str] = Field(..., max_length=100)  # Reject >100 skills with 422
    preferred_skills: List[str] = Field(default_factory=list, max_length=100)

class MatchResponse(BaseModel):
    score: float
    matched_required: List[str]
    missing_required: List[str]
    model_version: str
    latency_ms: float
    request_id: str

@app.get("/healthz")
def healthz():
    return {"status": "ok", "model_version": MODEL_VERSION}

@app.post("/api/v1/match", response_model=MatchResponse)
def match_candidate(payload: MatchRequest):
    start = time.perf_counter()
    taxonomy = APP_STATE.get("taxonomy") or load_taxonomy()
    config = APP_STATE.get("config") or load_config()

    extracted = extract_skills(payload.candidate_resume, taxonomy)
    candidate_dict = {
        "skills": extracted["canonical_skills"],
        "resume_text": payload.candidate_resume,
        "years_experience": payload.candidate_years_exp,
    }
    job_dict = {
        "required_skills": payload.required_skills,
        "preferred_skills": payload.preferred_skills,
        "description": f"{payload.job_title} {' '.join(payload.required_skills)}",
        "min_years_experience": 1.0,
    }

    result = score_candidate_job(candidate_dict, job_dict, config)
    latency_ms = round((time.perf_counter() - start) * 1000, 2)

    return MatchResponse(
        score=result["score"],
        matched_required=result["matched_required"],
        missing_required=result["missing_required"],
        model_version=MODEL_VERSION,
        latency_ms=latency_ms,
        request_id=f"req_{uuid.uuid4().hex[:6]}",
    )
