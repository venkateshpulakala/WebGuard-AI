import json
from pathlib import Path
import csv

REPORT_DIR = Path("app/scanner/reports")
OUTPUT_DIR = Path("app/ai/datasets")

VALID_SEVERITIES = {
    "info", "low", "medium", "high", "critical"
}


def prepare_transformer_dataset():

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    dataset = []

    report_files = list(REPORT_DIR.glob("*.json"))

    for report_file in report_files:

        with open(report_file, "r", encoding="utf-8") as file:
            report = json.load(file)

        vulnerabilities = report.get("vulnerabilities", [])

        for finding in vulnerabilities:

            title = finding.get("title") or finding.get("type", "")
            description = finding.get("description", "")
            evidence = finding.get("evidence", "")
            recommendation = finding.get("recommendation", "")
            category = finding.get("category", finding.get("type", ""))

            severity = str(
                finding.get("severity", "unknown")
            ).lower()

            validation_status = str(
                finding.get("validation_status", "unknown")
            ).lower()

            false_positive_status = str(
                finding.get("false_positive_status", "unknown")
            ).lower()

            text = f"""
            Title: {title}
            Category: {category}
            Description: {description}
            Evidence: {evidence}
            Recommendation: {recommendation}
            """

            if not text.strip():
                continue

            # Keep only recognized severity labels
            if severity not in VALID_SEVERITIES:
                continue

            # Mark whether the finding is suitable for training
            training_ready = (
                validation_status == "verified"
                and false_positive_status not in {
                    "confirmed",
                    "true"
                }
            )

            dataset.append({
                "text": " ".join(text.split()),
                "label": severity,
                "validation_status": validation_status,
                "training_ready": training_ready,
                "source_report": report_file.name
            })

    # Save all extracted records
    output_file = OUTPUT_DIR / "transformer_dataset.csv"

    with open(output_file, "w", newline="", encoding="utf-8") as file:

        fieldnames = [
            "text",
            "label",
            "validation_status",
            "training_ready",
            "source_report"
        ]

        writer = csv.DictWriter(file, fieldnames=fieldnames)

        writer.writeheader()
        writer.writerows(dataset)

    ready_count = sum(
        item["training_ready"] for item in dataset
    )

    print("\n========== TRANSFORMER DATASET ==========")
    print("Total records:", len(dataset))
    print("Training-ready records:", ready_count)
    print("Unverified records:", len(dataset) - ready_count)
    print("Saved to:", output_file)


if __name__ == "__main__":
    prepare_transformer_dataset()