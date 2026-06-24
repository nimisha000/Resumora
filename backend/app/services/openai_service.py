import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

genai.configure(
    api_key=os.getenv("GEMINI_API_KEY")
)

model = genai.GenerativeModel("gemini-2.5-flash")


def tailor_resume(
    resume_text,
    job_description
):
    prompt = f"""
You are an expert ATS resume writer.

Resume:
{resume_text}

Job Description:
{job_description}

Rewrite ONLY:

1. Professional Summary
2. Skills Section

Do not invent experience.
Do not modify projects.
Do not modify education.

Return ONLY valid JSON:

{{
    "summary": "...",
    "skills": ["skill1","skill2"],
    "ats_score": 85
}}
"""

    response = model.generate_content(prompt)

    return response.text

def parse_resume_sections(resume_text):

    prompt = f"""
You are an expert resume parser.

Extract the following sections from the resume.

Return ONLY valid JSON.

Resume:
{resume_text}

Output:

{{
  "summary": "...",
  "skills": "...",
  "experience": "...",
  "education": "...",
  "achievements": "..."
}}
"""

    response = model.generate_content(prompt)

    return response.text