# PDF RAG Chatbot

##  Explanation

> It is a Python-based PDF RAG application using Flask, Chroma Cloud, and Google Gemini. When a PDF is uploaded, the application extracts the text using pypdf, splits it into overlapping chunks, adds page and source metadata, and stores the chunks in Chroma Cloud. When a user asks a question, relevant chunks are retrieved from Chroma and provided to Gemini as context to generate a grounded response.

## Running the Project

```bash
# Activate environment
source venv/bin/activate

# Start Flask
python app.py

# Verify Chroma
python testchroma.py

# Verify APIs
python verify_rag.py
```

Basic flow:

```text
1. Start Flask
2. Upload a PDF
3. Verify chunks in Chroma Cloud
4. Send a question to /api/query
5. Receive the RAG response
```

## RAG

RAG stands for **Retrieval-Augmented Generation**.

Instead of asking the LLM to answer only from its pretrained knowledge:

```text
Question
   ↓
LLM
   ↓
Answer
```

the application first retrieves relevant information:

```text
Question
   ↓
Retrieve relevant chunks (chroma.py)
   ↓
Provide chunks as context (rag.py)
   ↓
Gemini
   ↓
Answer
```

This allows the answer to be grounded in the uploaded documents.

If the required information is not present in the retrieved context, the application returns `"No such Information"`.

## Technology Stack

| Component       | Technology        |
| --------------- | ----------------- |
| Language        | Python            |
| REST API        | Flask             |
| PDF Processing  | pypdf             |
| Vector Database | Chroma Cloud      |
| LLM             | Google Gemini API |

## Project Structure

```text
GenAI_Simple/
│
├── app.py
├── chroma.py
├── ingest.py
├── rag.py
├── requirements.txt
├── testchroma.py
├── verify_rag.py
└── README.md
```

### File Responsibilities

| File               | Responsibility                                        |
| ------------------ | ----------------------------------------------------- |
| `app.py`           | Flask application and REST API routing                |
| `chroma.py`        | Chroma Cloud client, indexing, storage, and queries   |
| `ingest.py`        | PDF extraction and text chunking logic                |
| `rag.py`           | Prompt construction and Gemini response generation    |
| `testchroma.py`    | Manual Chroma Cloud verification                      |
| `verify_rag.py`    | Manual API verification                               |
| `requirements.txt` | Python dependencies                                   |

## Roles
### 1. Chroma

* Converts text → embeddings(Vectors)
* Stores document chunks + metadata
* Performs semantic similarity search
* Retrieves relevant Top-K chunks

### 2. LLM (Gemini)

* Understands the question + retrieved context
* Generates the final natural-language answer
* Follows instructions / grounded prompt
* Does not perform the document retrieval itself


## Environment Variables

The application uses:



```bash
export CHROMA_API_KEY="..."
export CHROMA_TENANT="..."
export CHROMA_DATABASE="test"
export GEMINI_API_KEY="..."
export GEMINI_MODEL="gemini-2.5-flash"
```


## Installation

Create a virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Run the Application

Start Flask:

```bash
python app.py
```

## API Endpoints

### 1. Upload PDF


Upload a PDF using multipart form data:

```bash
curl -X POST \
  http://localhost:5000/api/documents/upload \
  -F "file=@/path/to/sample.pdf"
```



If the same filename has already been processed, the application skips ingestion.

Example response:

```json
{
  "message": "PDF uploaded successfully",
  "filename": "sample.pdf",
  "chunks": 12
}
```

### 2. Query the RAG Application


```bash
curl -X POST \
  http://localhost:5000/api/query \
  -H "Content-Type: application/json" \
  -d '{"question":"What is the annual leave policy?"}'
```


## PDF Chunking

The current implementation uses character-based chunking in `ingest.py`:

```python
chunk_size = 3
overlap = 1

Text:       123456
Chunk 1:    123
Chunk 2:      345
Chunk 3:        56
```
## Embeddings / Vectors

Embeddings /Vectors represent text as numerical vectors.
For example: "Annual leave policy" = [0.21, -0.43, 0.87, ...]


## Chroma DB

### Table Schema 
1. ids: Unique ID for each record Eg:filename_pageno_chunk_no
2. documents: Actual text/chunk
3. metadatas: Extra information about the chunk Eg:[{"source": "file", "page": pageno, "chunk": chunkno}]
```
collection.add(
    ids=["sample.pdf_2_3"],
    documents=["There were 25 monkeys in the forest."],
    metadatas=[{"source": "sample.pdf", "page": 2, "chunk": 3}]
)
```

### Advantages
1. Converts text into  vectors automatically
Eg: There are 25 monkeys"` → `[0.21, -0.43, 0.87, ...]
```python
collection.add(documents=["There are 25 monkeys"], ids=["1"])
```
2. Natural-language search on Vectors and return String
3. Finds similar meaning, not just exact words
4. Returns Top-K relevant results
```python
collection.query(query_texts=["How many monkeys were there?"], n_results=3)
```
5. Supports metadata filtering Eg:`source="story.pdf"` → searches only that document
```python
collection.query(query_texts=["monkeys"], where={"source": "story.pdf"})
```


## RAG vs Fine-Tuning

| RAG                                    | Fine-Tuning                                   |
| -------------------------------------- | --------------------------------------------- |
| Retrieves information at query time    | Changes model behavior/weights                |
| Documents can be updated independently | Requires another training/fine-tuning process |
| Useful for document-based knowledge    | Useful for specialized behavior or style      |
| Uses a retrieval layer                 | Uses a trained model                          |


## Version 2
Chroma Cloud + Local LLM



## Data Engineering Perspective

This project demonstrates:

* Document ingestion
* Data extraction
* Data transformation
* Chunking
* Metadata management
* Vector storage
* Semantic retrieval
* REST API integration
* Duplicate handling
* Cloud service integration


