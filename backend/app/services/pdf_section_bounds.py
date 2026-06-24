import fitz


def find_section_bounds(
    pdf_path,
    section_name,
    next_section
):

    doc = fitz.open(pdf_path)

    for page_num in range(len(doc)):

        page = doc[page_num]

        current = page.search_for(section_name)
        nxt = page.search_for(next_section)

        if current and nxt:

            return {
                "page": page_num,
                "start_y": current[0].y0,
                "end_y": nxt[0].y0
            }

    return None