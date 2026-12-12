import json

from app.ai.feature_extraction.feature_extractor import extract_vae_features


report_path = "app/scanner/reports/scan_report_20261210_063629_648258.json"

with open(report_path, "r", encoding="utf-8") as file:
    report = json.load(file)


features = extract_vae_features(report)

print("Extracted VAE Features:")

for name, value in features.items():
    print(f"{name}: {value}")