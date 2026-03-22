"""
Skill Extractor Module
Matches resume/JD text against the curated skills database (skills.csv).
"""

import re
import os
import sys

_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

from backend.utils import get_skills_list

_SKILLS_CSV = os.path.join(_PROJECT_ROOT, "data", "skills.csv")


def _normalize(text: str) -> str:
    return re.sub(r'\s+', ' ', text.lower().strip())


def extract_skills(text: str, skills_list: list = None) -> list:
    """Scan text for known skills using whole-word regex matching."""
    if skills_list is None:
        skills_list = get_skills_list(_SKILLS_CSV)

    normalized_text = _normalize(text)
    seen, unique = set(), []

    for skill in skills_list:
        pattern = r'\b' + re.escape(_normalize(skill)) + r'\b'
        if re.search(pattern, normalized_text):
            key = _normalize(skill)
            if key not in seen:
                seen.add(key)
                unique.append(skill)

    return unique


def get_missing_skills(resume_skills: list, job_skills: list) -> list:
    """Skills in job description that are absent from resume."""
    resume_lower = {_normalize(s) for s in resume_skills}
    return [s for s in job_skills if _normalize(s) not in resume_lower]


def get_matched_skills(resume_skills: list, job_skills: list) -> list:
    """Skills present in both resume and job description."""
    resume_lower = {_normalize(s) for s in resume_skills}
    return [s for s in job_skills if _normalize(s) in resume_lower]
