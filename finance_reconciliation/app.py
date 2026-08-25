"""
app.py
ReconAI - AI Finance Reconciliation Dashboard Server
Flask backend serving the web dashboard and JSON API.
"""

import os
from flask import Flask, jsonify, render_template, request, send_from_directory
from reconcile import run_reconciliation
from generate_data import generate_synthetic_data

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")

app = Flask(__name__, template_folder=os.path.join(BASE_DIR, "templates"), static_folder=os.path.join(BASE_DIR, "static"))


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/reconcile", methods=["GET", "POST"])
def reconcile_endpoint():
    try:
        results = run_reconciliation(data_dir=DATA_DIR, out_dir=OUTPUT_DIR)
        return jsonify(results)
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500


@app.route("/api/generate-data", methods=["POST"])
def generate_data_endpoint():
    try:
        seed = request.json.get("seed") if request.is_json and request.json else None
        res = generate_synthetic_data(data_dir=DATA_DIR, seed=seed)
        return jsonify({
            "status": "success",
            "message": f"Generated {res['orders_count']} orders and {res['bank_count']} bank transactions.",
            "data": res
        })
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500


@app.route("/api/status", methods=["GET"])
def status_endpoint():
    orders_path = os.path.join(DATA_DIR, "orders.csv")
    bank_path = os.path.join(DATA_DIR, "bank_statement.csv")
    matched_path = os.path.join(OUTPUT_DIR, "matched.csv")
    exceptions_path = os.path.join(OUTPUT_DIR, "exceptions.csv")

    has_data = os.path.exists(orders_path) and os.path.exists(bank_path)
    has_output = os.path.exists(matched_path) and os.path.exists(exceptions_path)

    orders_count = 0
    bank_count = 0
    if has_data:
        try:
            with open(orders_path, "r", encoding="utf-8") as f:
                orders_count = max(0, sum(1 for _ in f) - 1)
            with open(bank_path, "r", encoding="utf-8") as f:
                bank_count = max(0, sum(1 for _ in f) - 1)
        except Exception:
            pass

    return jsonify({
        "status": "ok",
        "has_data": has_data,
        "has_output": has_output,
        "orders_count": orders_count,
        "bank_count": bank_count,
        "engine": "3-Layer Reconciliation Funnel (Exact + Fuzzy + LLM)"
    })


@app.route("/api/download/<file_type>", methods=["GET"])
def download_file(file_type):
    valid_files = {
        "matched": "matched.csv",
        "exceptions": "exceptions.csv",
        "summary": "summary.md",
        "orders": "orders.csv",
        "bank": "bank_statement.csv"
    }

    if file_type not in valid_files:
        return jsonify({"status": "error", "message": "Invalid file type requested"}), 400

    filename = valid_files[file_type]
    folder = DATA_DIR if file_type in ["orders", "bank"] else OUTPUT_DIR

    if not os.path.exists(os.path.join(folder, filename)):
        return jsonify({"status": "error", "message": f"{filename} does not exist yet"}), 404

    return send_from_directory(folder, filename, as_attachment=True)


if __name__ == "__main__":
    print("Starting ReconAI Dashboard Server at http://127.0.0.1:5000 ...")
    app.run(host="127.0.0.1", port=5000, debug=False)
