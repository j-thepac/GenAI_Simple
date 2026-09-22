import io
from flask import Flask, request, jsonify
from chroma import get_collection, document_exists
from ingest import process_pdf
from rag import query_rag


app = Flask(__name__)

"""
curl -X POST \
  http://localhost:5000/api/documents/upload \
  -F "file=@/path/to/sample.pdf"
"""
@app.route("/api/documents/upload", methods=["POST"])
def upload_pdf():
    file = request.files.get('file') 
    try:
        collection = get_collection()
        if document_exists(file.filename, collection):
            return jsonify({"message": f"Already processed {file.filename}"}), 200
        result = process_pdf(io.BytesIO(file.read()), file.filename, collection)
        return jsonify(result), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


"""
curl -X POST \
  http://localhost:5000/api/query \
  -H "Content-Type: application/json" \
  -d '{"question":"What is the annual leave policy?"}'
"""
@app.route("/api/query", methods=["POST"])
def query_rag_endpoint():
    try:
        body = request.get_json() or {}
        chroma=get_collection()
        res=query_rag(chroma, body['question'])
        return jsonify(res), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
