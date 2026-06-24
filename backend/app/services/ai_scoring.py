def calculate_ats_score(text: str):
    score = 0

    keywords = [
        "python",
        "sql",
        "machine learning",
        "data",
        "ai",
        "fastapi",
        "django",
        "flask",
        "postgresql"
    ]

    text = text.lower()

    for keyword in keywords:
        if keyword in text:
            score += 10

    score = min(score, 100)

    return {
        "ats_score": score
    }


def get_role_suggestion(text: str):
    text = text.lower()

    if "machine learning" in text or "ai" in text:
        return "Data Scientist"

    elif "fastapi" in text or "django" in text:
        return "Backend Developer"

    elif "react" in text:
        return "Frontend Developer"

    elif "sql" in text:
        return "Data Analyst"

    return "Software Engineer"


def get_resume_feedback(score: int):
    if score >= 80:
        return "Excellent ATS score."

    elif score >= 60:
        return "Good resume. Add more relevant keywords."

    else:
        return "Improve skills section and add more technical keywords."


def match_resume_with_job(resume_skills, job_description):
    job_description = job_description.lower()

    matched_skills = []
    missing_skills = []

    for skill in resume_skills:
        if skill.lower() in job_description:
            matched_skills.append(skill)
        else:
            missing_skills.append(skill)

    total_skills = len(resume_skills)

    if total_skills == 0:
        match_percentage = 0
    else:
        match_percentage = int(
            (len(matched_skills) / total_skills) * 100
        )

    return {
        "match_percentage": match_percentage,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills
    }