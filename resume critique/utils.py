import io
import PyPDF2
import docx
from pydantic import BaseModel, Field
from typing import List, Optional

class WeaknessItem(BaseModel):
    gap: str = Field(description="The specific issue or gap in the resume.")
    evidence: str = Field(description="Exact section or text in the resume where this is visible, or if it is missing.")
    fix: str = Field(description="Actionable advice on how to rewrite or resolve this weakness.")

class BulletOptimizationItem(BaseModel):
    original: str = Field(description="The original bullet point from the resume.")
    optimized: str = Field(description="The optimized rewrite of the bullet point using the Google XYZ or STAR method (quantified impact, action verb, technical tools).")
    rationale: str = Field(description="Brief explanation of why the rewrite is stronger and how it helps.")

class ProjectItem(BaseModel):
    title: str = Field(description="Descriptive name of the suggested project.")
    tech_stack: List[str] = Field(description="List of technologies, libraries, or frameworks to use.")
    difficulty: str = Field(description="Difficulty level: Beginner, Intermediate, or Advanced.")
    description: str = Field(description="Detailed step-by-step description of what to build and how it bridges the gaps.")

class ATSAnalysis(BaseModel):
    matched_skills: List[str] = Field(description="Skills/keywords found in both the resume and the job description.")
    missing_skills: List[str] = Field(description="Important skills/keywords from the job description that are missing from the resume.")

class ResumeCritique(BaseModel):
    score: int = Field(description="Hireability/match score from 0 to 100.")
    score_reason: str = Field(description="Brief summary of why this score was given.")
    summary: str = Field(description="Concise 4-6 line recap of candidate's background, key roles, and education.")
    strengths: List[str] = Field(description="2-3 key strengths found in the resume.")
    weaknesses: List[WeaknessItem] = Field(description="List of weak points or gaps and how to fix them.")
    ats_analysis: ATSAnalysis = Field(description="ATS keyword and skill gap analysis.")
    bullet_optimization: List[BulletOptimizationItem] = Field(description="3-5 bullet point optimization recommendations.")
    projects: List[ProjectItem] = Field(description="2 tailored project recommendations to close the skill gap.")

def extract_text_from_pdf(file_bytes: io.BytesIO) -> str:
    reader = PyPDF2.PdfReader(file_bytes)
    text = ""
    for page in reader.pages:
        extracted = page.extract_text()
        if extracted:
            text += extracted + "\n"
    return text

def extract_text_from_docx(file_bytes: io.BytesIO) -> str:
    document = docx.Document(file_bytes)
    return "\n".join(p.text for p in document.paragraphs)

def extract_text_from_file(file) -> str:
    if file.type == "application/pdf":
        return extract_text_from_pdf(io.BytesIO(file.read()))
    elif file.type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
        return extract_text_from_docx(io.BytesIO(file.read()))
    else:  # plain text
        return file.read().decode("utf-8", errors="ignore")

def generate_markdown_report(critique: ResumeCritique, filename: str, job_role: str) -> str:
    target = job_role.strip() if job_role else "General Applications"
    md = f"""# AI Resume Critique & Optimization Report
**Target Job Role:** {target}
**Overall Hireability Score:** {critique.score}/100

---

## 📊 Overview & Summary
{critique.summary}

**Score Rationale:**
{critique.score_reason}

---

## 🌟 Key Strengths
"""
    for s in critique.strengths:
        md += f"- {s}\n"

    md += """
---

## ❌ Critical Gaps & Areas for Improvement
"""
    for w in critique.weaknesses:
        md += f"### {w.gap}\n"
        md += f"- **Evidence/Location:** {w.evidence}\n"
        md += f"- **Recommendation:** {w.fix}\n\n"

    md += """
---

## 🛠️ Skill & ATS Keyword Gap Analysis
### Matched Skills
"""
    if critique.ats_analysis.matched_skills:
        md += ", ".join(f"`{sk}`" for sk in critique.ats_analysis.matched_skills) + "\n"
    else:
        md += "*None identified.*\n"

    md += "\n### Missing Skills / Keywords\n"
    if critique.ats_analysis.missing_skills:
        md += ", ".join(f"`{sk}`" for sk in critique.ats_analysis.missing_skills) + "\n"
    else:
        md += "*None identified. Good job! Additionally optimize for the role details.*\n"

    md += """
---

## 📝 Resume Bullet Point Rewrites
"""
    for item in critique.bullet_optimization:
        md += f"- **Original:** *\"{item.original}\"*\n"
        md += f"  - **Optimized Rewrite:** **\"{item.optimized}\"**\n"
        md += f"  - **Rationale:** {item.rationale}\n\n"

    md += """
---

## 💡 Recommended Projects to Close Gaps
"""
    for p in critique.projects:
        md += f"### {p.title} ({p.difficulty} Level)\n"
        md += f"- **Recommended Tech Stack:** {', '.join(p.tech_stack)}\n"
        md += f"- **Description & Roadmap:**\n{p.description}\n\n"

    return md
