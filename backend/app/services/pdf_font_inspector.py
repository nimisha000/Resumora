import fitz


def inspect_pdf_fonts(pdf_path):

    doc = fitz.open(pdf_path)

    result = []

    for page_num in range(len(doc)):

        page = doc[page_num]

        data = page.get_text("dict")

        for block in data["blocks"]:

            if "lines" not in block:
                continue

            for line in block["lines"]:

                for span in line["spans"]:

                    result.append({
                        "text": span["text"],
                        "font": span["font"],
                        "size": span["size"]
                    })

    return result[:50]