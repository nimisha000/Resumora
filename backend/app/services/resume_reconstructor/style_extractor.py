import fitz


def extract_resume_style(pdf_path):

    doc = fitz.open(pdf_path)

    styles = {}

    for page in doc:

        data = page.get_text("dict")

        for block in data["blocks"]:

            if "lines" not in block:
                continue

            for line in block["lines"]:

                for span in line["spans"]:

                    font = span["font"]
                    size = round(span["size"], 2)

                    key = f"{font}_{size}"

                    styles[key] = styles.get(
                        key,
                        0
                    ) + len(span["text"])

    doc.close()

    return styles