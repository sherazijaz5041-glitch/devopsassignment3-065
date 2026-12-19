import json
import os
from datetime import datetime

from flask import Flask, jsonify, request

app = Flask(__name__)

STORAGE_DIR = os.path.join(os.path.dirname(__file__), "received_reports")
os.makedirs(STORAGE_DIR, exist_ok=True)
LATEST_PATH = os.path.join(STORAGE_DIR, "latest_report.json")


@app.route("/", methods=["GET"])
def home():
    files = sorted(
        [f for f in os.listdir(STORAGE_DIR) if f.endswith(".json") and f != "latest_report.json"],
        reverse=True,
    )
    return jsonify(
        {
            "service": "FA23-BSE-065 Local CI Report Receiver",
            "status": "listening",
            "received_count": len(files),
            "files": files,
        }
    )


@app.route("/reports", methods=["GET"])
def list_reports():
    reports = []
    for fname in sorted(os.listdir(STORAGE_DIR)):
        if fname.endswith(".json") and fname != "latest_report.json":
            with open(os.path.join(STORAGE_DIR, fname), "r", encoding="utf-8") as f:
                reports.append({"file": fname, "report": json.load(f)})
    return jsonify(reports)


@app.route("/report", methods=["POST"])
def receive_report():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Expected valid JSON body"}), 400

    build_num = str(data.get("build_number", "unknown"))
    status = str(data.get("status", "UNKNOWN")).upper()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"build_{build_num}_{status}_{timestamp}.json"
    filepath = os.path.join(STORAGE_DIR, filename)

    data["received_at"] = datetime.now().isoformat()

    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    with open(LATEST_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

    print(
        f"[REPORT RECEIVED] Build #{build_num} | Status: {status} | "
        f"Total: {data.get('total')} | Passed: {data.get('passed')} | Failed: {data.get('failed')} | "
        f"Saved: {filename}",
        flush=True,
    )
    return jsonify({"message": "Report received and saved", "file": filename, "status": status}), 200


if __name__ == "__main__":
    print("Starting FA23-BSE-065 Flask Report Receiver on http://0.0.0.0:5001 ...", flush=True)
    app.run(host="0.0.0.0", port=5001, debug=False)
