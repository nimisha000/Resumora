import re

# Simple AI-like extraction (we can upgrade later to real OpenAI)
def extract_skills(text: str):
    skills_db = [
        "python", "java", "javascript", "react", "fastapi",
        "django", "sql", "postgresql", "mongodb", "machine learning",
        "ai", "deep learning", "html", "css", "nodejs"
    ]

    text_lower = text.lower()

    found_skills = []

    for skill in skills_db:
        if skill in text_lower:
            found_skills.append(skill)

    return list(set(found_skills))


def extract_email(text: str):
    match = re.findall(r"[\w\.-]+@[\w\.-]+", text)
    return match[0] if match else None


def extract_phone(text: str):
    match = re.findall(r"\+?\d[\d\s\-]{8,15}", text)
    return match[0] if match else None