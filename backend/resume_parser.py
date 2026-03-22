"""
Resume Parser Module
Extracts text from PDF/DOCX and parses: name, email, phone, skills, projects.
Education and Experience sections are intentionally excluded.
"""

import io
import os
import re
import sys

_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

import pdfplumber
from docx import Document
from backend.utils import clean_text, extract_email, extract_phone

# ── Sections to completely ignore during parsing ──────────────────────────────
IGNORE_SECTIONS = {
    "education", "experience", "work experience", "employment history",
    "employment", "internship", "internships", "academic background",
    "academic qualifications", "qualifications", "work history",
}

# ── Sections that signal we are inside projects / skills ─────────────────────
PROJECT_SECTIONS = {"projects", "personal projects", "academic projects", "key projects"}
SKILLS_SECTIONS  = {"skills", "technical skills", "core skills", "tools", "technologies",
                    "tools & technologies", "tech stack", "key skills"}


def _is_section_header(line: str) -> str | None:
    """
    Return the normalized section name if the line looks like a section header,
    otherwise return None.
    A header is a short line (≤6 words) with no sentence-ending punctuation.
    """
    stripped = line.strip().rstrip(":").strip()
    if not stripped or len(stripped) > 60:
        return None
    words = stripped.split()
    if len(words) > 6:
        return None
    # Must be mostly alphabetic (no long numbers / symbols)
    if re.search(r'\d{4}', stripped):
        return None
    return stripped.lower()


def _clean_line(line: str) -> str:
    """Remove noise characters: literal \\n, pipes, bullet variants, extra spaces."""
    line = re.sub(r'\\n', ' ', line)           # literal \n strings
    line = re.sub(r'[|•·▪▸►‣⁃]', ' ', line)  # bullets / pipes
    line = re.sub(r'\s+', ' ', line)           # collapse whitespace
    return line.strip()


def _split_into_sections(text: str) -> dict:
    """
    Walk through resume lines and bucket them by section.
    Returns dict: { section_name: [lines] }
    Sections in IGNORE_SECTIONS are skipped entirely.
    """
    sections: dict = {"_header": []}  # _header = lines before first section
    current = "_header"
    skip    = False

    for raw_line in text.split("\n"):
        line = _clean_line(raw_line)
        if not line:
            continue

        header = _is_section_header(line)
        if header:
            if header in IGNORE_SECTIONS:
                skip    = True
                current = "_ignored"
            else:
                skip    = False
                current = header
                if current not in sections:
                    sections[current] = []
            continue

        if not skip:
            sections.setdefault(current, []).append(line)

    return sections


# ── Individual extractors ─────────────────────────────────────────────────────

def extract_text_from_pdf(file_bytes: bytes) -> str:
    text = ""
    with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    return clean_text(text)


def extract_text_from_docx(file_bytes: bytes) -> str:
    doc = Document(io.BytesIO(file_bytes))
    paragraphs = [para.text for para in doc.paragraphs if para.text.strip()]
    return clean_text("\n".join(paragraphs))


def extract_text(file_bytes: bytes, filename: str) -> str:
    ext = filename.lower().split(".")[-1]
    if ext == "pdf":
        return extract_text_from_pdf(file_bytes)
    elif ext == "docx":
        return extract_text_from_docx(file_bytes)
    raise ValueError(f"Unsupported format: .{ext}. Upload PDF or DOCX.")


def extract_name(header_lines: list) -> str:
    """Pick the first short capitalized line from the header block as the name."""
    skip = {"resume", "curriculum", "vitae", "profile", "summary", "objective",
            "contact", "address", "email", "phone", "linkedin", "github"}
    for line in header_lines[:10]:
        words = line.split()
        if (2 <= len(words) <= 4
                and line[0].isupper()
                and not any(kw in line.lower() for kw in skip)
                and not re.search(r'\d', line)
                and not re.search(r'[@|]', line)):
            return line
    return "Not found"


def extract_projects(sections: dict) -> list:
    """Collect lines from any project-related section."""
    projects = []
    for sec_name, lines in sections.items():
        if sec_name in PROJECT_SECTIONS:
            for line in lines:
                if line and len(line) > 5:
                    projects.append(line)
    # Deduplicate while preserving order
    seen, unique = set(), []
    for p in projects:
        if p.lower() not in seen:
            seen.add(p.lower())
            unique.append(p)
    return unique[:10]


def extract_skills_from_sections(sections: dict) -> list:
    """
    Pull skills listed explicitly in skills/tools sections.
    Splits comma/semicolon separated lines into individual tokens.
    """
    raw = []
    for sec_name, lines in sections.items():
        if sec_name in SKILLS_SECTIONS:
            for line in lines:
                # Split on common delimiters
                tokens = re.split(r'[,;/|]', line)
                for tok in tokens:
                    tok = tok.strip()
                    if tok and len(tok) > 1:
                        raw.append(tok)

    seen, unique = set(), []
    for s in raw:
        if s.lower() not in seen:
            seen.add(s.lower())
            unique.append(s)
    return unique


# ── Main pipeline ─────────────────────────────────────────────────────────────

def parse_resume(file_bytes: bytes, filename: str) -> dict:
    """
    Parse resume and return only: name, email, phone, skills, projects.
    Education and Experience are excluded entirely.
    """
    raw_text = extract_text(file_bytes, filename)
    sections = _split_into_sections(raw_text)

    header_lines = sections.get("_header", [])

    return {
        "raw_text": raw_text,
        "name":     extract_name(header_lines),
        "email":    extract_email(raw_text),
        "phone":    extract_phone(raw_text),
        "skills":   extract_skills_from_sections(sections),
        "projects": extract_projects(sections),
    }
