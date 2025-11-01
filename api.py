from flask import Flask, request, jsonify
from data_loader.data_loader import DataLoader
from qa_engine.qa_engine import QASystem

app = Flask(__name__)

# Uncomment if serving to JavaScript/browser clients
# from flask_cors import CORS
# CORS(app)

loader = DataLoader("data")
loader.load_all_csvs()
loader.load_rainfall()
system = QASystem(loader.dataframes)

@app.route("/api/ask", methods=["POST"])
def api_ask():
    try:
        if not request.is_json:
            return jsonify({"error": "Invalid content-type, must be application/json"}), 400
        data = request.json or {}
        q = data.get("question", "")
        if not q:
            return jsonify({"error": "No question in request"}), 400
        answer = system.search(q)
        return jsonify({"question": q, "answer": answer})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(debug=True, port=8000)
