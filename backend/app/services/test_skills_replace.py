import fitz

doc = fitz.open(
    "backend/uploads/Nimisha_A_Resume.pdf"
)

page = doc[0]

# Skills section body only
skills_rect = fitz.Rect(
    47.10,
    458.43,
    539.07,
    560
)

page.add_redact_annot(
    skills_rect,
    fill=(1, 1, 1)
)

page.apply_redactions()

new_skills = """
Languages: Python, Java

Backend: Django, FastAPI, REST APIs,
PostgreSQL, MySQL

AI/ML: Machine Learning,
Prompt Engineering

Tools: Git, GitHub, VS Code

Concepts: DSA, OOP,
Database Management
"""

result = page.insert_textbox(
    skills_rect,
    new_skills,
    fontsize=5
)
print("RESULT =", result)

if result < 0:
    print("TEXT DOES NOT FIT!")
else:
    print("TEXT FITS!")

doc.save(
    "backend/uploads/skills_replaced.pdf"
)
print("RESULT =", result)

doc.save(
    "backend/uploads/skills_replaced.pdf"
)

doc.close()

print("DONE")