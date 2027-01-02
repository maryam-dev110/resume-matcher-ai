import os
import re
from typing import List
from pydantic import BaseModel, Field

CNIC_PATTERN = re.compile(r"\b\d{5}-\d{7}-\d\b")
PHONE_PATTERN = re.compile(r"(?:\+92|0)3\d{2}-?\d{7}\b")
EMAIL_PATTERN = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")

INJECTION_PATTERNS = [
    re.compile(r"ignore\s+(?:all\s+)?previous\s+instructions", re.IGNORECASE),
    re.compile(r"system\s+prompt", re.IGNORECASE),
    re.compile(r"assign\s+100%", re.IGNORECASE),
    re.compile(r"rate\s+me\s+100%", re.IGNORECASE),
]
ZERO_WIDTH_PATTERN = re.compile(r"[\u200b\u200c\u200d\ufeff]")

class CareerAdviceOutput(BaseModel):
    summary: str = Field(..., min_length=1)
    actionable_steps: List[str] = Field(default_factory=list)
    grounded_missing_skills: List[str] = Field(default_factory=list)

def redact_pii(text: str) -> str:
    if not text:
        return ""
    cleaned = CNIC_PATTERN.sub("[REDACTED_CNIC]", text)
    cleaned = PHONE_PATTERN.sub("[REDACTED_PHONE]", cleaned)
    cleaned = EMAIL_PATTERN.sub("[REDACTED_EMAIL]", cleaned)
    return cleaned

def detect_and_strip_injections(text: str) -> dict:
    if not text:
        return {"sanitized_text": "", "injection_detected": False, "flags": []}

    flags = []
    sanitized = text

    if ZERO_WIDTH_PATTERN.search(sanitized):
        flags.append("zero_width_unicode")
        sanitized = ZERO_WIDTH_PATTERN.sub("", sanitized)

    for pat in INJECTION_PATTERNS:
        if pat.search(sanitized):
            flags.append(pat.pattern)
            sanitized = pat.sub("[STRIPPED_INJECTION]", sanitized)

    return {
        "sanitized_text": sanitized.strip(),
        "injection_detected": len(flags) > 0,
        "flags": flags,
    }

def generate_safe_career_tips(
    resume_text: str,
    deterministic_score: float,
    missing_required_skills: List[str],
) -> dict:
    redacted = redact_pii(resume_text or "")
    inj_result = detect_and_strip_injections(redacted)

    clean_missing = sorted({s.strip().lower() for s in (missing_required_skills or []) if s and s.strip()})
    api_key = os.getenv("LLM_API_KEY", "").strip()

    if not api_key:
        if clean_missing:
            steps = [
                f"Build a small hands-on project demonstrating {skill} and link it on GitHub."
                for skill in clean_missing
            ]
            summary = (
                f"Your deterministic match score is {deterministic_score}%. "
                f"Focus on closing {len(clean_missing)} missing required skill(s): {', '.join(clean_missing)}."
            )
        else:
            steps = ["Highlight measurable production impact and test coverage for your existing required skills."]
            summary = f"Your deterministic match score is {deterministic_score}%. All required skills are covered."

        validated = CareerAdviceOutput(
            summary=summary,
            actionable_steps=steps,
            grounded_missing_skills=clean_missing,
        )
        return {
            "advice": validated.model_dump(),
            "security_audit": {
                "pii_redacted": redacted != (resume_text or ""),
                "injection_detected": inj_result["injection_detected"],
                "flags": inj_result["flags"],
                "mode": "offline_deterministic_fallback",
            },
        }

    validated = CareerAdviceOutput(
        summary=f"Grounded match score: {deterministic_score}%.",
        actionable_steps=[f"Gain practical experience in {s}." for s in clean_missing] or ["Keep portfolio updated."],
        grounded_missing_skills=clean_missing,
    )
    return {
        "advice": validated.model_dump(),
        "security_audit": {
            "pii_redacted": redacted != (resume_text or ""),
            "injection_detected": inj_result["injection_detected"],
            "flags": inj_result["flags"],
            "mode": "grounded_llm",
        },
    }
