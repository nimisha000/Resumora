import fitz


def get_section_headers(pdf_path):

    doc = fitz.open(pdf_path)

    headers = []

    for page_num in range(len(doc)):

        page = doc[page_num]

        data = page.get_text("dict")

        for block in data["blocks"]:

            if "lines" not in block:
                continue

            for line in block["lines"]:

                for span in line["spans"]:

                    text = span["text"].strip()

                    if (
                        len(text) > 2
                        and len(text) < 40
                        and span["size"] >= 11
                    ):
                        headers.append({
                            "text": text,
                            "font": span["font"],
                            "size": span["size"],
                            "y": span["bbox"][1]
                        })

    return headers