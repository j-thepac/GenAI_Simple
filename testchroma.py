
import os
import chromadb

text = "Apple is Red,Sky is blue,Grass is green"
chunks = []
chunk_size = 14
overlap = 2

for start in range(0, len(text), chunk_size - overlap):
    chunk = text[start:start + chunk_size]
    if chunk: chunks.append(chunk)
ids = [f"chunk_{i}" for i in range(len(chunks))]

client = chromadb.CloudClient(
    api_key=os.environ.get("CHROMA_API_KEY"),
    tenant=os.environ.get("CHROMA_TENANT"),
    database="test",
)
collection = client.get_or_create_collection("test")
collection.add(ids=ids,documents=chunks)
results = collection.query(query_texts=["Sky is "],n_results=1)
print(results["documents"])
client.delete_collection("test")