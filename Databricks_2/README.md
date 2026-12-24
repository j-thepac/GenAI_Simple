# PDF RAG Chatbot

Minimal PDF RAG API using Flask, Databricks Delta, AI Search, and Google Gemini.

## Flow

```text
PDF -> chunks -> Delta table -> AI Search index -> Gemini answer
```

## Files

```text
Databricks_2/
├── app.py
├── databricks_store.py
├── requirements.txt
└── README.md
```

- `app.py` exposes upload and query APIs.
- `databricks_store.py` creates the table and search index and handles SQL and search operations.

## Configuration

The Databricks settings are defined in `databricks_store.py`:

```python
host = "dbc-ca14e64a-1c24.cloud.databricks.com"
warehouse = "/sql/1.0/warehouses/fdb09c29eb46f72a"
ai_search = "bde55f9a-b183-4654-baac-ea0b1375b674"
table = "rag_catalog.rag_schema.pdf_chunks"
index = "rag_catalog.rag_schema.pdf_chunks_index"
token = os.environ["DATABRICKS_TOKEN"]
```

Set secrets in the environment:

```bash
export DATABRICKS_TOKEN="<your-token>"
export GEMINI_API_KEY="<your-gemini-api-key>"
```

## Environment Navigation

| Environment variable | Where to get it |
| --- | --- |
| `DATABRICKS_HOST` | Workspace browser URL |
| `DATABRICKS_TOKEN` | User Settings → Developer → Access tokens |
| `DATABRICKS_HTTP_PATH` | SQL Warehouses → select warehouse → Connection details |
| `DATABRICKS_VS_ENDPOINT` | AI Search → Endpoints |
| `DATABRICKS_SOURCE_TABLE` | Catalog Explorer → select the Delta table |
| `DATABRICKS_INDEX_NAME` | Catalog Explorer → select the Vector Search index |

## Environment Example

```bash

export DATABRICKS_TOKEN="<personal-access-token>"
export GEMINI_API_KEY="<gemini-api-key>"
```

## Install

```bash
cd GenAI_Simple/Databricks_2
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Setup

Run once:

```bash
python databricks_store.py
```

This creates the Delta table if it does not exist and creates the `STANDARD` AI Search endpoint and `TRIGGERED` Delta Sync index.

On startup, the app syncs existing table rows to the index and waits for that sync to finish. New uploads also sync before the upload API returns. Wait for setup to complete before querying.

Table schema:

```sql
CREATE TABLE rag_catalog.rag_schema.pdf_chunks (
  id STRING NOT NULL,
  text STRING NOT NULL,
  source STRING NOT NULL
) USING DELTA
TBLPROPERTIES ('delta.enableChangeDataFeed' = 'true');
```

The ID format is `filename:page:chunk`.

## Run

```bash
python app.py
```

## Upload PDF

```bash
curl -X POST http://localhost:5000/api/documents/upload \
  -F "file=@/home/deepak/Programming/GenAI_Simple/documents/monkey_and_crocodile.pdf"
```

## Ask a Question

```bash
curl -X POST http://localhost:5000/api/query \
  -H "Content-Type: application/json" \
  -d '{"question":"What is the story about?"}'
```

Optional `source` filters results to one uploaded PDF:

```bash
curl -X POST http://localhost:5000/api/query \
  -H "Content-Type: application/json" \
  -d '{"question":"What is the story about?","top_k":3,"source":"monkey_and_crocodile.pdf"}'
```
