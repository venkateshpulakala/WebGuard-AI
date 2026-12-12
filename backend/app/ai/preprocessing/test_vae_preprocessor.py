import json
from pathlib import Path

from app.ai.feature_extraction.feature_extractor import extract_vae_features
from app.ai.preprocessing.vae_preprocessor import VAEPreprocessor


REPORT_DIR = Path("app/scanner/reports")

feature_list = []

# Read all scan reports
for report_path in REPORT_DIR.glob("*.json"):

    with open(report_path, "r", encoding="utf-8") as file:
        report = json.load(file)

    features = extract_vae_features(report)
    feature_list.append(features)


if len(feature_list) < 2:
    print("Please collect at least 2 scan reports.")
    raise SystemExit


preprocessor = VAEPreprocessor()

normalized_features = preprocessor.fit_transform(feature_list)

print("\n========== ORIGINAL FEATURES ==========")

for features in feature_list:
    print(features)

print("\n========== NORMALIZED FEATURES ==========")
print(normalized_features)

print("\nDataset shape:", normalized_features.shape)