import fitz


def find_section_locations(pdf_path):

    doc = fitz.open(pdf_path)

    locations = []

    for page_num in range(len(doc)):

        page = doc[page_num]

        blocks = page.get_text("blocks")

        for block in blocks:

            x0, y0, x1, y1, text, *_ = block

            if text:

                locations.append({
                    "page": page_num + 1,
                    "text": text.strip(),
                    "x0": x0,
                    "y0": y0,
                    "x1": x1,
                    "y1": y1
                })

    return locations