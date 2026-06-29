import streamlit as st
import PyPDF2
import docx
import io
import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(page_title="AI Resume Critiquer", page_icon="📝", layout="centered")

st.title("📝 AI Resume Critiquer")
st.markdown(
    "Upload your resume, tell it which job you're targeting, and get structured AI feedback"
)

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# --- Sidebar: API key + model settings ---
with st.sidebar:
    st.header("Settings")

    key_input = st.text_input(
        "Groq API key",
        value=GROQ_API_KEY or "",
        type="password",
        help="Used only for this session, never saved. Get a free key at console.groq.com",
    )

    if key_input:
        GROQ_API_KEY = key_input

    # NOTE: mixtral-8x7b-32768 and gemma2-9b-it have been removed from
    # Groq's platform (model_decommissioned). Swapped in the current
    # production models from https://console.groq.com/docs/models
    model = st.selectbox(
        "Model",
        [
            "openai/gpt-oss-120b",
            "openai/gpt-oss-20b",
            "llama-3.3-70b-versatile",
            "llama-3.1-8b-instant",
        ],
        index=0,
    )

    st.caption("No key yet? Get one free at https://console.groq.com/keys")

# --- Inputs ---
uploaded_file = st.file_uploader("Upload your resume", type=["pdf", "txt", "docx"])

job_role = st.text_input(
    "Target job title (optional)",
    placeholder="e.g. Senior Data Analyst"
)

job_description = st.text_area(
    "Paste the job description (optional — improves accuracy a lot)",
    height=150
)

analyze = st.button("Analyze Resume", type="primary")


# --- Text extraction helpers ---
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

    elif (
        file.type
        == "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    ):
        return extract_text_from_docx(io.BytesIO(file.read()))

    else:
        return file.read().decode("utf-8", errors="ignore")


# --- Prompt builder ---
def build_prompt(resume_text: str, job_role: str, job_description: str) -> str:
    target = job_role.strip() if job_role else "general job applications"

    jd_block = (
        f"\nJob Description:\n{job_description.strip()}\n"
        if job_description.strip()
        else ""
    )

    return f"""You are reviewing a resume for this target: {target}.
{jd_block}
Resume Content:
\"\"\"
{resume_text}
\"\"\"

Analyze the resume and respond in this structured Markdown format:

## Overall Score
A score out of 10, plus a one-sentence summary of the resume's biggest opportunity.

## Strengths
3-5 bullet points on what already works well.

## Areas to Improve
3-5 specific, actionable bullet points. Reference the exact section or line where relevant.

## ATS & Keyword Optimization
Note any formatting that could hurt ATS parsing (tables, columns, graphics, headers/footers), and list important keywords from the target role/job description that are missing from the resume.

## Rewrite Suggestions
Pick 2-3 weak bullet points from the resume and show a "Before → After" rewrite for each, focused on quantifying impact.

## Next Steps
A short, prioritized checklist (3-5 items) of what to fix first.
"""


# --- Main flow ---
if analyze:
    if not uploaded_file:
        st.warning("Please upload a resume file first.")
        st.stop()

    if not GROQ_API_KEY:
        st.error(
            "No Groq API key found. Add one in the sidebar, or set GROQ_API_KEY in a .env file."
        )
        st.stop()

    try:
        with st.spinner("Reading file..."):
            file_content = extract_text_from_file(uploaded_file)

        if not file_content.strip():
            st.error(
                "Couldn't extract any text from this file. If it's a PDF, make sure it's "
                "text-based and not a scanned image."
            )
            st.stop()

        prompt = build_prompt(
            file_content,
            job_role,
            job_description
        )

        client = Groq(api_key=GROQ_API_KEY)

        with st.spinner("Analyzing your resume..."):
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are an expert resume reviewer and recruiter with "
                            "15+ years of hiring experience across tech, finance, "
                            "and consulting. You give direct, specific, and "
                            "actionable feedback."
                        ),
                    },
                    {
                        "role": "user",
                        "content": prompt,
                    },
                ],
                temperature=0.6,
                max_tokens=1500,
            )

        result = response.choices[0].message.content

        st.markdown("---")
        st.markdown(result)

        with st.expander("View extracted resume text"):
            st.text(file_content)

    except Exception as e:
        st.error(f"An error occurred: {str(e)}")