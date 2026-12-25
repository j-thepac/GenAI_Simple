import os
from flask import Flask, request, jsonify
from pypdf import PdfReader
from google import genai
import databricks_store as store

app = Flask(__name__)
model =  "gemini-3.5-flash-lite"
gemini = genai.Client(api_key=os.getenv("GEMINI_API_KEY", ""))

"""
curl -X POST http://localhost:5000/upload \
  -F "file=@/home/deepak/Programming/GenAI_Simple/documents/monkey_and_crocodile.pdf"
"""

@app.post("/upload")
def upload():
    file = request.files.get("file")
    if store.source_exists(file.filename):return jsonify(error="duplicate"), 409
    reader = PdfReader(file.stream)
    rows = []
    size, overlap = 800, 100
    for page_number, page in enumerate(reader.pages, 1):
        text = page.extract_text()
        for i, n in enumerate(range(0, len(text), size - overlap), 1):
            rows.append((f"{file.filename}:{page_number}:{i}", text[n:n + size], file.filename))
    if not rows: return jsonify(error="PDF has no text"), 400
    store.add(rows)
    return jsonify(source=file.filename, chunks=len(rows))

@app.post("/query")
def query():
    matches = store.search(question=request.json["question"], top_k=3, source=request.json.get("source"))
    if not matches: return jsonify(error="No matching PDF chunks found"), 404
    context = "\n\n".join(row[1] for row in matches)
    prompt = f"Answer only from the context.\nContext:\n{context}\n\nQuestion: {request.json["question"]}"
    answer = gemini.models.generate_content(model=model, contents=prompt).text
    return jsonify(answer=answer, sources=list(dict.fromkeys(row[2] for row in matches)))

if __name__ == "__main__":
    store.setup()
    app.run(host="0.0.0.0", port=5000)
