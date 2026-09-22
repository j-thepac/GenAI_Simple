import os
import chromadb

client = chromadb.CloudClient(
    api_key=os.environ.get("CHROMA_API_KEY"),
    tenant=os.environ.get("CHROMA_TENANT"),
    database="test",
)

# print("Collections:")
# print(client.list_collections())

collection = client.get_or_create_collection(name="sample")
# print("\nCollection name:", collection.name)
# print("Total count:", collection.count())
# print("\nPeek:")
# print(collection.peek())
print(collection.get(where={"source": "monkey_and_crocodile.pdf"}))