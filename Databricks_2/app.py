import os
from flask import Flask, request, jsonify
from pypdf import PdfReader
from google import genai
import databricks_store as store

app = Flask(__name__)
model =  "gemini-3.5-flash"
gemini = genai.Client(api_key=os.getenv("GEMINI_API_KEY", ""))

def chunks(text, size=800, overlap=100):
    text = " ".join(text.split())
    if not text:return []
    result = []
    for start in range(0, len(text), size - overlap):
        result.append(text[start:start + size])
        if start + size >= len(text):break
    return result

@app.post("/api/documents/upload")
def upload():
    file = request.files.get("file")
    if not file or not file.filename:
        return jsonify(error="file is required"), 400
    if store.source_exists(file.filename):
        return jsonify(error="this PDF has already been uploaded"), 409
    
    reader = PdfReader(file.stream)
    rows = []
    for page_number, page in enumerate(reader.pages, 1):
        chunks_list = chunks(page.extract_text() or "")
        for chunk_number, text in enumerate(chunks_list, 1):
            rows.append((f"{file.filename}:{page_number}:{chunk_number}", text, file.filename))
    if not rows:
        return jsonify(error="PDF has no text"), 400
    store.replace_source(file.filename, rows)
    return jsonify(source=file.filename, chunks=len(rows))

@app.post("/api/query")
def query():
    data = request.get_json(silent=True) or {}
    question = data.get("question", "")
    matches = store.search(question, top_k=3, source=data.get("source"))
    if not matches: return jsonify(error="No matching PDF chunks found"), 404
    context = "\n\n".join(row[1] for row in matches)
    prompt = f"Answer only from the context.\nContext:\n{context}\n\nQuestion: {question}"
    answer = gemini.models.generate_content(model=model, contents=prompt).text
    return jsonify(answer=answer, sources=list(dict.fromkeys(row[2] for row in matches)))

if __name__ == "__main__":
    store.setup()
    app.run(host="0.0.0.0", port=5000)
