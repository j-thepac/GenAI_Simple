import os
from datetime import timedelta
import databricks.sql
from databricks.ai_search.client import VectorSearchClient

host = "dbc-ca14e64a-1c24.cloud.databricks.com"
warehouse = "/sql/1.0/warehouses/fdb09c29eb46f72a"
ai_search = "bde55f9a-b183-4654-baac-ea0b1375b674"
table = "rag_catalog.rag_schema.pdf_chunks"
index = "rag_catalog.rag_schema.pdf_chunks_index"
token = os.environ["DATABRICKS_TOKEN"]
model = "databricks-bge-large-en"

client = VectorSearchClient(workspace_url=f"https://{host}", personal_access_token=token)
db = databricks.sql.connect(server_hostname=host, http_path=warehouse, access_token=token)

def setup():
    db.cursor().execute(f"CREATE CATALOG IF NOT EXISTS rag_catalog")
    db.cursor().execute(f"CREATE SCHEMA IF NOT EXISTS rag_catalog.rag_schema")
    db.cursor().execute(f"CREATE TABLE IF NOT EXISTS {table} (id STRING NOT NULL, text STRING NOT NULL, source STRING NOT NULL) USING DELTA TBLPROPERTIES ('delta.enableChangeDataFeed' = 'true')")
    try:
        client.create_endpoint(name=ai_search, endpoint_type="STANDARD")
    except Exception:pass
    try:
        client.create_delta_sync_index(endpoint_name=ai_search, source_table_name=table, index_name=index, pipeline_type="TRIGGERED", primary_key="id", embedding_source_column="text", embedding_model_endpoint_name=model)
    except Exception:
        pass
    vector_index = client.get_index(ai_search, index)
    vector_index.sync()
    vector_index.wait_until_ready(timeout=timedelta(minutes=10), wait_for_updates=True)

def replace_source(source, rows):
    cursor = db.cursor()
    cursor.execute(f"DELETE FROM {table} WHERE source = ?", [source])
    cursor.executemany(f"INSERT INTO {table} (id, text, source) VALUES (?, ?, ?)", rows)
    vector_index = client.get_index(ai_search, index)
    vector_index.sync()
    vector_index.wait_until_ready(timeout=timedelta(minutes=10), wait_for_updates=True)

def source_exists(source):
    cursor = db.cursor()
    cursor.execute(f"SELECT 1 FROM {table} WHERE source = ? LIMIT 1", [source])
    return cursor.fetchone() is not None

def search(query, top_k=3, source=None):
    args = {"query_text": query, "columns": ["id", "text", "source"], "num_results": top_k}
    if source:
        args["filters"] = {"source": source}
    result = client.get_index(ai_search, index).similarity_search(**args)
    return result.get("result", {}).get("data_array", [])

if __name__ == "__main__":
    setup()
