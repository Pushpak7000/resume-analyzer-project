"""
Utility functions for the Resume Analyzer project.
"""

import re
import os


def clean_text(text: str) -> str:
    """Remove extra whitespace and normalize text."""
    text = re.sub(r'\s+', ' ', text)
    text = text.strip()
    return text


def extract_email(text: str) -> str:
    """Extract email address from text using regex."""
    pattern = r'[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}'
    match = re.search(pattern, text)
    return match.group(0) if match else "Not found"


def extract_phone(text: str) -> str:
    """Extract phone number from text using regex."""
    pattern = r'(\+?\d[\d\s\-().]{7,}\d)'
    match = re.search(pattern, text)
    return match.group(0).strip() if match else "Not found"


def get_skills_list(csv_path: str) -> list:
    """Load skills from CSV file and return as a list."""
    import pandas as pd
    if not os.path.exists(csv_path):
        return []
    df = pd.read_csv(csv_path)
    return [s.strip() for s in df['skill'].dropna().tolist()]


def generate_suggestions(missing_skills: list) -> str:
    """Generate improvement suggestions based on missing skills."""
    if not missing_skills:
        return "Great job! Your resume closely matches the job description. Consider tailoring your summary section to highlight relevant achievements."

    suggestions = []
    suggestions.append("To improve your match score, consider the following:")
    suggestions.append(f"\nYou are missing {len(missing_skills)} skill(s) required for this role:")

    for skill in missing_skills:
        suggestions.append(f"  - {skill}")

    suggestions.append("\nRecommendations:")
    suggestions.append("  1. Add relevant projects or certifications that demonstrate these skills.")
    suggestions.append("  2. Take online courses (Coursera, Udemy, edX) to fill skill gaps.")
    suggestions.append("  3. Contribute to open-source projects using these technologies.")
    suggestions.append("  4. Update your resume summary to highlight transferable skills.")
    suggestions.append("  5. Quantify your achievements with metrics where possible.")

    return "\n".join(suggestions)


def suggest_job_roles(resume_skills: list) -> list:
    """Suggest job roles based on detected resume skills."""
    role_map = {
        "Data Scientist": ["Python", "Machine Learning", "Statistics", "Pandas", "NumPy", "Scikit-learn", "Deep Learning"],
        "Data Engineer": ["Python", "SQL", "Spark", "Kafka", "Airflow", "ETL", "Data Pipeline", "AWS"],
        "ML Engineer": ["Python", "TensorFlow", "PyTorch", "Docker", "Kubernetes", "MLflow", "Deep Learning"],
        "Backend Developer": ["Python", "FastAPI", "Flask", "Django", "REST API", "PostgreSQL", "Docker"],
        "Frontend Developer": ["JavaScript", "TypeScript", "React", "Node.js", "Figma"],
        "DevOps Engineer": ["Docker", "Kubernetes", "CI/CD", "AWS", "Linux", "Bash", "Terraform"],
        "NLP Engineer": ["NLP", "BERT", "Transformers", "Python", "Hugging Face", "Deep Learning"],
        "Data Analyst": ["SQL", "Python", "Tableau", "Power BI", "Excel", "Statistics", "Data Analysis"],
        "Computer Vision Engineer": ["Computer Vision", "OpenCV", "Python", "Deep Learning", "TensorFlow", "PyTorch"],
        "Full Stack Developer": ["JavaScript", "React", "Node.js", "Python", "REST API", "MongoDB", "SQL"],
    }

    resume_skills_lower = [s.lower() for s in resume_skills]
    role_scores = {}

    for role, required_skills in role_map.items():
        matched = sum(1 for s in required_skills if s.lower() in resume_skills_lower)
        score = round((matched / len(required_skills)) * 100, 1)
        if score > 0:
            role_scores[role] = score

    # Sort by score descending, return top 5
    sorted_roles = sorted(role_scores.items(), key=lambda x: x[1], reverse=True)
    return sorted_roles[:5]
