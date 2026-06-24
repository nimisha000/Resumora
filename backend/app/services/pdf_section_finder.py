import fitz


def find_section(pdf_path, section_name):

    doc = fitz.open(pdf_path)

    for page_num in range(len(doc)):

        page = doc[page_num]

        areas = page.search_for(section_name)

        if areas:

            return {
                "page": page_num,
                "rect": str(areas[0])
            }

    return None