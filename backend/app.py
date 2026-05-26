import os
from flask import Flask, request, jsonify
from flask_cors import CORS
from backend.retrieval.agent import query_pipeline

app = Flask(__name__)

# Enable Cross-Origin Resource Sharing (CORS) for Next.js frontend (running on port 3000)
CORS(app, resources={r"/api/*": {"origins": ["http://localhost:3000", "http://127.0.0.1:3000"]}})

@app.route("/api/query", methods=["POST"])
def handle_query():
    """
    Accepts JSON body: {"query": "..."}
    Executes the GraphRAG query pipeline and returns the complete execution plan and synthesized response.
    """
    data = request.get_json()
    if not data or "query" not in data:
        return jsonify({"error": "Missing 'query' in request body"}), 400

    user_query = data["query"].strip()
    if not user_query:
        return jsonify({"error": "Query cannot be empty"}), 400

    try:
        print(f"\n[API] Processing query: '{user_query}'")
        result = query_pipeline(user_query)
        return jsonify(result), 200
    except Exception as e:
        print(f"[API] Error processing query: {e}")
        return jsonify({"error": f"An error occurred during query execution: {str(e)}"}), 500

@app.route("/api/health", methods=["GET"])
def health_check():
    """Simple API health check endpoint."""
    return jsonify({"status": "healthy"}), 200

if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    print(f"Starting GraphRAG API Server on port {port}...")
    app.run(host="127.0.0.1", port=port, debug=False)
