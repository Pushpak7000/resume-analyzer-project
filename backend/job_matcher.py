"""
Job Matcher Module
Uses Sentence-BERT embeddings and cosine similarity to score
resume-to-job-description match.
"""

import os
import sys

_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from models.nlp_model_loader import get_embedding


def compute_match_score(resume_text: str, job_description: str) -> float:
    """
    Encode both texts with Sentence-BERT and return cosine similarity * 100.
    Returns a float between 0.0 and 100.0.
    """
    resume_emb = get_embedding(resume_text).reshape(1, -1)
    job_emb    = get_embedding(job_description).reshape(1, -1)
    similarity = cosine_similarity(resume_emb, job_emb)[0][0]
    return round(float(np.clip(similarity, 0.0, 1.0)) * 100, 2)


def compute_skill_match_score(resume_skills: list, job_skills: list) -> float:
    """Skill overlap percentage (0–100) as a secondary confidence metric."""
    if not job_skills:
        return 0.0
    resume_lower = {s.lower() for s in resume_skills}
    matched = sum(1 for s in job_skills if s.lower() in resume_lower)
    return round((matched / len(job_skills)) * 100, 2)


def get_confidence_label(score: float) -> str:
    if score >= 80: return "Excellent Match"
    if score >= 60: return "Good Match"
    if score >= 40: return "Moderate Match"
    if score >= 20: return "Weak Match"
    return "Poor Match"
