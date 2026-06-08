from langchain_text_splitters import RecursiveCharacterTextSplitter


def split_pages(pages: list[dict]) -> list[dict]:
    splitter = RecursiveCharacterTextSplitter(chunk_size=400,chunk_overlap=100,)
    chunks = []
    for page in pages:
        splits = splitter.split_text(page["content"])
        for split in splits:
            if split.strip():
                chunks.append({
                    "page_number": page["page_number"],
                    "content": split.strip(),
                })
    return chunks