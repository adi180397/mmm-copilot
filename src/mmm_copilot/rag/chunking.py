"""Split documents into chunks that follow the page's headings."""
from langchain_core.documents import Document
from langchain_text_splitters import MarkdownHeaderTextSplitter, RecursiveCharacterTextSplitter

from .settings import CHUNK_OVERLAP, CHUNK_SIZE, MIN_CHUNK_CHARS

HEADERS = [("#", "h1"), ("##", "h2"), ("###", "h3")]


def split_documents(docs: list[Document]) -> list[Document]:
    by_heading = MarkdownHeaderTextSplitter(HEADERS, strip_headers=True)
    by_size = RecursiveCharacterTextSplitter(chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP)
    chunks = []
    for doc in docs:
        n = 0
        for section in by_heading.split_text(doc.page_content):
            heading = " > ".join(section.metadata[k] for k in ("h2", "h3") if k in section.metadata)
            for piece in by_size.split_text(section.page_content):
                if len(piece.strip()) < MIN_CHUNK_CHARS:
                    continue
                # a small label on every chunk, so the text on its own still says which page/section it is from
                label = f"Page: {doc.metadata['title']}" + (f"\nSection: {heading}" if heading else "")
                chunks.append(Document(page_content=f"{label}\n\n{piece.strip()}", metadata={
                    **doc.metadata, "heading": heading, "chunk_id": f"{doc.metadata['file']}#{n}"}))
                n += 1
    return chunks