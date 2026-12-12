import json
import csv
from pathlib import Path

from app.ai.feature_extraction.feature_extractor import (
    extract_vae_features
)

REPORT_DIR = Path("app/scanner/reports")
OUTPUT_DIR = Path("app/ai/datasets")

FEATURE_COLUMNS = [
    "status_code",
    "response_size",
    "redirect_count",
    "endpoint_count",
    "page_count",
    "form_count",
    "script_count",
    "security_header_count",
    "vulnerability_count"
]


def prepare_vae_dataset():

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    report_files = list(REPORT_DIR.glob("*.json"))

    if not report_files:
        print("No scan reports found.")
        return

    dataset = []

    for report_file in report_files:

        try:
            with open(report_file, "r", encoding="utf-8") as file:
                report = json.load(file)

            features = extract_vae_features(report)

            row = {
                "source_report": report_file.name
            }

            for column in FEATURE_COLUMNS:
                row[column] = features.get(column, 0)

            dataset.append(row)

        except Exception as error:
            print(f"Error processing {report_file.name}: {error}")

    if not dataset:
        print("No valid feature records found.")
        return

    output_file = OUTPUT_DIR / "vae_dataset.csv"

    with open(output_file, "w", newline="", encoding="utf-8") as file:

        fieldnames = ["source_report"] + FEATURE_COLUMNS

        writer = csv.DictWriter(file, fieldnames=fieldnames)

        writer.writeheader()
        writer.writerows(dataset)

    print("\n========== VAE DATASET ==========")
    print("Total scan reports:", len(dataset))
    print("Number of features:", len(FEATURE_COLUMNS))
    print("Dataset shape:", (len(dataset), len(FEATURE_COLUMNS)))
    print("Saved to:", output_file)


if __name__ == "__main__":
    prepare_vae_dataset()