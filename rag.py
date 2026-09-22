import os
import requests
from typing import Dict, Any
from chromadb.api.models.Collection import Collection
from chroma import query_chunks
from google import genai


PROMPT = """Answer the question using only the context below.
If the answer is not found in the context say:I don't know based on the provided documents."
--- CONTEXT ---
{}
--- QUESTION ---
{}
--- ANSWER ---
"""


def build_grounded_prompt(question: str, context_chunks: list) -> str:
    formatted_context = ""
    for idx, chunk in enumerate(context_chunks, 1):
        meta = chunk.get("metadata", {})
        source = meta.get("source", "Unknown")
        page = meta.get("page", "?")
        formatted_context += (
            f"Chunk {idx} [Source: {source}, Page {page}]:\n"
            f"{chunk.get('text', '')}\n\n"
        )
    return PROMPT.format(formatted_context.strip(),question )

def call_gemini(prompt: str) -> str:
    api_key = os.getenv("GEMINI_API_KEY")
    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(model="gemini-3.6-flash", contents=prompt)
    return response.text


def query_rag(chroma: Collection, question: str, top_k: int = 3) -> Dict[str, Any]:
    chunks = query_chunks(question, chroma, top_k=top_k)
    if not chunks:
        return {"answer": "No such Information", "sources": []}
    prompt = build_grounded_prompt(question, chunks)
    answer = call_gemini(prompt)
    seen_sources, sources = set(), []
    for chunk in chunks:
        meta = chunk.get("metadata", {})
        source_file, page_num = meta.get("source", "Unknown"), meta.get("page", 1)
        source_key = (source_file, page_num)
        if source_key not in seen_sources:
            seen_sources.add(source_key)
            sources.append({"file": source_file, "page": page_num})
    return {"answer": answer.strip(), "sources": sources}
