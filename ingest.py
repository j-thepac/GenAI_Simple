import io
from typing import Any, Dict
from pypdf import PdfReader
from chromadb.api.models.Collection import Collection
from chroma import store_chunks

def process_pdf(file_stream: io.BytesIO, filename: str, collection: Collection, chunk_size: int = 1000, overlap: int = 200) -> Dict[str, Any]:
    reader = PdfReader(file_stream)
    ids, documents, metadatas = [], [], []
    for page_idx, page in enumerate(reader.pages, start=1):
        text = (page.extract_text() or "").strip()
        if not text:
            continue
        start, chunk_num = 0, 1
        while start < len(text):
            chunk = text[start:start + chunk_size]
            ids.append(f"{filename}_{page_idx}_{chunk_num}")
            documents.append(chunk)
            metadatas.append({"source": filename, "page": page_idx, "chunk": chunk_num})
            chunk_num += 1
            start += max(1, chunk_size - overlap)
    if not ids:
        return {"message": "No text extracted from PDF", "filename": filename, "chunks": 0}
    store_chunks(ids, documents, metadatas, collection)
    return {"message": "PDF uploaded successfully", "filename": filename, "chunks": len(ids)}
