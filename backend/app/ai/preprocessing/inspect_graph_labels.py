import json
from pathlib import Path

from app.ai.feature_extraction.rgcn_feature_extractor import (
    extract_rgcn_graph
)

REPORT_DIR = Path("app/scanner/reports")

report_files = sorted(
    REPORT_DIR.glob("*.json"),
    key=lambda file: file.stat().st_mtime,
    reverse=True
)

if not report_files:
    print("No scan reports found.")
    exit()

with open(report_files[0], "r", encoding="utf-8") as file:
    report = json.load(file)

graph = extract_rgcn_graph(report)

print("\n========== VULNERABILITY NODE DETAILS ==========")

for node, attributes in graph.nodes(data=True):

    node_text = str(node).lower()
    attributes_text = str(attributes).lower()

    if "vulnerability" in node_text or "vulnerability" in attributes_text:

        print("\nNode:", node)
        print("Attributes:", attributes)

        print("Severity:", attributes.get("severity"))
        print("Validation:", attributes.get("validation_status"))
        print("False positive:", attributes.get("false_positive_status"))