import json
from app.ai.feature_extraction.transformer_preprocessor import (
    extract_transformer_text
)


from pathlib import Path

REPORT_PATH = Path("app") / "scanner" / "reports" / "scan_report_20261210_063629_648258.json"

with open(REPORT_PATH, "r", encoding="utf-8") as file:
    report = json.load(file)

findings = extract_transformer_text(report)

print("\n========== TRANSFORMER TEXT ==========")

for index, finding in enumerate(findings, start=1):
    print(f"\nFinding {index}:")
    print(finding)

print("\nTotal findings:", len(findings))


print("\n========== RAW VULNERABILITY ==========")
print(json.dumps(report["vulnerabilities"][0], indent=4))