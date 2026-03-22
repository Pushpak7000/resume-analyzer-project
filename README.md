# AI Resume Analyzer & Job Match System

An AI-powered full-stack application that analyzes your resume against a job description
using Sentence-BERT embeddings and NLP to give you actionable insights.

## Features

- Upload PDF or DOCX resumes
- Semantic match score via Sentence-BERT (all-MiniLM-L6-v2)
- Skill extraction from both resume and job description
- Matched vs. missing skill detection
- Resume improvement suggestions
- Suggested job roles based on your skills
- Skill match bar chart visualization
- Downloadable PDF analysis report
- Modern glassmorphism UI with Streamlit

## Project Structure

```
resume_analyzer_project/
├── backend/
│   ├── main.py            # FastAPI REST API (optional standalone use)
│   ├── resume_parser.py   # PDF/DOCX text extraction + spaCy NER
│   ├── skill_extractor.py # Skill matching against skills.csv
│   ├── job_matcher.py     # Sentence-BERT cosine similarity scoring
│   └── utils.py           # Helpers: email/phone extraction, suggestions
├── models/
│   └── nlp_model_loader.py  # Cached Sentence-BERT model loader
├── data/
│   └── skills.csv           # Curated skill database (~90 skills)
├── frontend/
│   └── streamlit_app.py     # Full Streamlit UI
├── requirements.txt
└── README.md
```

## Installation

### 1. Clone / navigate to the project

```bash
cd resume_analyzer_project
```

### 2. Create a virtual environment (recommended)

```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Download spaCy language model

```bash
python -m spacy download en_core_web_sm
```

## Running the App

```bash
streamlit run frontend/streamlit_app.py
```

The app opens at `http://localhost:8501` in your browser.

> The Sentence-BERT model (`all-MiniLM-L6-v2`) downloads automatically on first run (~90 MB).

## Optional: Run the FastAPI backend standalone

```bash
uvicorn backend.main:app --reload
```

API docs available at `http://localhost:8000/docs`

## Example Usage

1. Open the Streamlit app in your browser.
2. Upload a PDF or DOCX resume using the left panel.
3. Paste a job description into the right panel (a sample is pre-filled).
4. Click **Analyze Resume**.
5. View your match score, skill gaps, suggestions, and role recommendations.
6. Download the PDF report.

## How It Works

| Step | Description |
|------|-------------|
| Text Extraction | `pdfplumber` (PDF) / `python-docx` (DOCX) |
| NER | `spaCy en_core_web_sm` for name, education, experience |
| Skill Matching | Regex whole-word match against `skills.csv` |
| Semantic Score | Sentence-BERT cosine similarity (0–100%) |
| Skill Score | Overlap percentage of job skills found in resume |
| Overall Score | 60% semantic + 40% skill overlap |
| Report | `fpdf2` PDF generation |

## Dependencies

See `requirements.txt` for the full list. Key libraries:

- `sentence-transformers` — Sentence-BERT embeddings
- `spacy` — Named Entity Recognition
- `pdfplumber` / `python-docx` — Resume parsing
- `streamlit` + `plotly` — UI and charts
- `scikit-learn` — Cosine similarity
- `fpdf2` — PDF report generation
- `fastapi` — Optional REST API layer
