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

#1 question and multiple contexts 
def build_grounded_prompt(question: str, context_chunks: list) -> str:
    formatted_context = ""
    for idx, chunk in enumerate(context_chunks, 1):
        formatted_context += f'Chunk {idx}:{chunk["text"]}\n\n'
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
    srcs=set()
    for chunk in chunks:
        srcs.add(f"file:{chunk["metadata"]["source"]},page:{chunk["metadata"]["page"]}")
    return {"answer": answer.strip(), "sources": list(srcs)}
