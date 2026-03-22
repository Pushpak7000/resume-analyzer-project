"""
Main Backend API — FastAPI
Serves the HTML frontend and exposes POST /analyze endpoint.
Run from project root: uvicorn backend.main:app --reload
"""

import sys
import os

# Ensure project root is always on sys.path regardless of working directory
_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import List

from backend.resume_parser import parse_resume
from backend.skill_extractor import extract_skills, get_missing_skills, get_matched_skills
from backend.job_matcher import compute_match_score, compute_skill_match_score, get_confidence_label
from backend.utils import generate_suggestions, suggest_job_roles, get_skills_list

_SKILLS_CSV    = os.path.join(_PROJECT_ROOT, "data", "skills.csv")
_FRONTEND_DIR  = os.path.join(_PROJECT_ROOT, "frontend")

app = FastAPI(
    title="AI Resume Analyzer API",
    description="Analyzes resumes against job descriptions using NLP.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Pydantic model ────────────────────────────────────────────────────────────
class AnalysisResult(BaseModel):
    name: str
    email: str
    phone: str
    skills: List[str]
    projects: List[str]
    resume_skills: List[str]
    job_skills: List[str]
    matched_skills: List[str]
    missing_skills: List[str]
    semantic_score: float
    skill_score: float
    confidence_label: str
    suggestions: str
    suggested_roles: List[dict]


# ── Routes ────────────────────────────────────────────────────────────────────
@app.get("/")
def root():
    """Serve the frontend HTML."""
    return FileResponse(os.path.join(_FRONTEND_DIR, "index.html"))


@app.post("/analyze", response_model=AnalysisResult)
async def analyze_resume(
    file: UploadFile = File(...),
    job_description: str = Form(...),
):
    filename = file.filename or ""
    if not filename.lower().endswith((".pdf", ".docx")):
        raise HTTPException(status_code=400, detail="Only PDF and DOCX files are supported.")

    file_bytes = await file.read()
    if not file_bytes:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    parsed        = parse_resume(file_bytes, filename)
    resume_text   = parsed["raw_text"]
    skills_list   = get_skills_list(_SKILLS_CSV)

    resume_skills  = extract_skills(resume_text, skills_list)
    job_skills     = extract_skills(job_description, skills_list)

    semantic_score   = compute_match_score(resume_text, job_description)
    skill_score      = compute_skill_match_score(resume_skills, job_skills)
    confidence_label = get_confidence_label(semantic_score)

    matched_skills = get_matched_skills(resume_skills, job_skills)
    missing_skills = get_missing_skills(resume_skills, job_skills)

    suggestions         = generate_suggestions(missing_skills)
    suggested_roles_raw = suggest_job_roles(resume_skills)
    suggested_roles     = [{"role": r, "score": s} for r, s in suggested_roles_raw]

    return AnalysisResult(
        name=parsed["name"],
        email=parsed["email"],
        phone=parsed["phone"],
        skills=parsed["skills"],
        projects=parsed["projects"],
        resume_skills=resume_skills,
        job_skills=job_skills,
        matched_skills=matched_skills,
        missing_skills=missing_skills,
        semantic_score=semantic_score,
        skill_score=skill_score,
        confidence_label=confidence_label,
        suggestions=suggestions,
        suggested_roles=suggested_roles,
    )


# ── Static files (mount LAST so /analyze route takes priority) ────────────────
app.mount("/static", StaticFiles(directory=_FRONTEND_DIR), name="static")
