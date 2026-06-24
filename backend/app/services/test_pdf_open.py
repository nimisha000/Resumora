import fitz

doc = fitz.open(
    "backend/uploads/Nimisha_A_Resume.pdf"
)

page = doc[0]

blocks = page.get_text("blocks")

for block in blocks:
    print(block)