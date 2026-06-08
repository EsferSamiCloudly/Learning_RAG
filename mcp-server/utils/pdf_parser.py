import io

from pypdf import PdfReader


def parse_pdf(contents: bytes) -> list[dict]:
    reader = PdfReader(io.BytesIO(contents))
    pages = []
    for i, page in enumerate(reader.pages):
        text = page.extract_text()
        if text and text.strip():
            pages.append({
                "page_number": i + 1,
                "content": text.strip(),
            })
    return pages