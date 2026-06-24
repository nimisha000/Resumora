import fitz

PDF_PATH = "backend/uploads/Nimisha_A_Resume.pdf"
OUTPUT_PATH = "backend/uploads/updated_resume.pdf"

# Objective section coordinates
OBJECTIVE_RECT = fitz.Rect(
    39.68,
    81.39,
    526.67,
    152.31
)

NEW_SUMMARY = """
Motivated Python Backend Developer with
experience in REST APIs, PostgreSQL,
AI Integration and scalable backend
application development.
"""


def get_original_font(page):

    data = page.get_text("dict")

    for block in data["blocks"]:

        if "lines" not in block:
            continue

        for line in block["lines"]:

            for span in line["spans"]:

                if "Motivated Full Stack" in span["text"]:

                    return {
                        "font": span["font"],
                        "size": span["size"]
                    }

    return {
        "font": "helv",
        "size": 10
    }


def replace_objective():

    doc = fitz.open(PDF_PATH)

    page = doc[0]

    style = get_original_font(page)

    print("FONT:", style["font"])
    print("SIZE:", style["size"])

    page.add_redact_annot(
        OBJECTIVE_RECT,
        fill=(1, 1, 1)
    )

    page.apply_redactions()

    page.insert_textbox(
        OBJECTIVE_RECT,
        NEW_SUMMARY,
        fontsize=style["size"]
    )

    doc.save(OUTPUT_PATH)

    doc.close()

    print("DONE")


if __name__ == "__main__":
    replace_objective()

