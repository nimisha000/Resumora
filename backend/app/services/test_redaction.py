import fitz

doc = fitz.open(
    "backend/uploads/Nimisha_A_Resume.pdf"
)

page = doc[0]

rect = fitz.Rect(
    39.68,
    81.39,
    526.67,
    152.31
)

page.add_redact_annot(
    rect,
    fill=(1, 1, 1)
)

page.apply_redactions()

doc.save(
    "backend/uploads/redacted_resume.pdf"
)

print("DONE")