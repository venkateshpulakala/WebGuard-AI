import json
from pathlib import Path

from app.ai.models.vae_predictor import detect_anomaly


REPORT_DIR = Path("app/scanner/reports")

reports = list(REPORT_DIR.glob("*.json"))

if not reports:
    raise FileNotFoundError("No scan reports found!")

latest_report = max(
    reports,
    key=lambda file: file.stat().st_mtime
)

with open(latest_report, "r", encoding="utf-8") as file:
    report = json.load(file)


result = detect_anomaly(report)

print("\n========== VAE ANOMALY DETECTION ==========")

print("Anomaly Score:", result["anomaly_score"])
print("Threshold:", result["threshold"])
print("Status:", result["status"])
print("Is Anomaly:", result["is_anomaly"])