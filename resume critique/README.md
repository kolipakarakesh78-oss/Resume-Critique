# AI Resume Critiquer 📝

A fast, interactive Streamlit application that uses Groq's high-speed LLMs to provide structured, actionable feedback on your resume based on a target job description. 

## Features
- **File Support:** Upload your resume in PDF, DOCX, or TXT formats.
- **Targeted Feedback:** Optionally provide a target job title and job description for more tailored advice.
- **Structured Critique:** Get a comprehensive review including:
  - Overall Score & Biggest Opportunity
  - Strengths & Areas to Improve
  - ATS & Keyword Optimization
  - Bullet Point Rewrite Suggestions
  - Next Steps Action Plan
- **Fast Inference:** Powered by the Groq API for rapid feedback.

## Requirements
- Python 3.13+
- A [Groq API Key](https://console.groq.com/keys)

## Installation

1. **Clone the repository** (or navigate to the project directory).

2. **Install dependencies:**
   You can install the required packages using pip:
   ```bash
   pip install -r requirements.txt
   ```
   *Note: This project uses `pyproject.toml` and has a `uv.lock` file, so you can also use `uv` for dependency management.*

3. **Set up environment variables:**
   Create a `.env` file in the root directory and add your Groq API key:
   ```env
   GROQ_API_KEY=your_groq_api_key_here
   ```
   *(Alternatively, you can provide the API key directly in the app's sidebar during runtime).*

## Usage

Run the application using Streamlit:

```bash
streamlit run main.py
```

Open your browser to the URL provided in the terminal (usually `http://localhost:8501`). Upload your resume, configure the settings in the sidebar, and click **Analyze Resume** to get your critique!
