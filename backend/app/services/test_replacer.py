from pdf_text_replacer import replace_objective

replace_objective(
    pdf_path="backend/uploads/Nimisha_A_Resume.pdf",
    output_path="backend/uploads/replaced_resume.pdf",
    new_summary="""
Motivated Python Backend Developer with
experience in Django, PostgreSQL,
REST APIs and AI-powered applications.
"""
)

print("SUCCESS")