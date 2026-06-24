import fitz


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


def replace_objective(
    pdf_path,
    output_path,
    new_summary
):

    doc = fitz.open(pdf_path)

    page = doc[0]

    style = get_original_font(page)

    rect = fitz.Rect(
        39.68,
        95,
        526.67,
        152.31
    )

    page.add_redact_annot(
        rect,
        fill=(1, 1, 1)
    )

    page.apply_redactions()

    result = page.insert_textbox(
        rect,
        new_summary,
        fontsize=9
    )

    print("INSERT RESULT:", result)

    doc.save(output_path)

    doc.close()

    return output_path

def replace_summary_and_skills(
    pdf_path,
    output_path,
    summary_text,
    skills_text
):

    doc = fitz.open(pdf_path)

    page = doc[0]

    summary_rect = fitz.Rect(
        39.68,
        95,
        526.67,
        152.31
    )

    skills_rect = fitz.Rect(
        47.10,
        458.43,
        539.07,
        580
    )