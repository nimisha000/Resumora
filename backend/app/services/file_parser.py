from pypdf import PdfReader
import docx


def clean_text(text: str):
    if not text:
        return ""

    # remove null characters
    text = text.replace("\x00", "")

    # remove extra spaces
    text = text.strip()

    return text


def extract_text_from_pdf(file_path: str):
    reader = PdfReader(file_path)

    text = ""

    for page in reader.pages:
        page_text = page.extract_text()

        if page_text:
            text += page_text + "\n"

    return clean_text(text)


def extract_text_from_docx(file_path: str):
    doc = docx.Document(file_path)

    text = "\n".join(
        para.text
        for para in doc.paragraphs
        if para.text
    )

    return clean_text(text)