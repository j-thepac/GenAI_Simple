import os
import chromadb
from chromadb.api.models.Collection import Collection

def get_collection(name: str = "sample") -> Collection:
    client = chromadb.CloudClient(
        api_key=os.getenv("CHROMA_API_KEY"),
        tenant=os.getenv("CHROMA_TENANT"),
        database=os.getenv("CHROMA_DATABASE", "test")
    )
    return client.get_or_create_collection(name=name)

def document_exists(filename: str, collection: Collection) -> bool:
    res = collection.get(where={"source": filename})
    return bool(res and res.get("ids"))

def store_chunks(ids: list, documents: list, metadatas: list, collection: Collection):
    collection.add(ids=ids, documents=documents, metadatas=metadatas)

def query_chunks(question: str, chroma: Collection, top_k: int = 3) -> list:
    res = chroma.query(query_texts=[question], n_results=top_k)
    if not res or not res.get("documents") or not res["documents"]:
        return []
    docs = res["documents"][0]
    metas = res["metadatas"][0] if res.get("metadatas") else [{}] * len(docs)
    return [{"text": doc, "metadata": meta} for doc, meta in zip(docs, metas)]

