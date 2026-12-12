import json
import torch
import os
from pathlib import Path

from app.ai.feature_extraction.rgcn_feature_extractor import (
    extract_rgcn_graph
)

from app.ai.preprocessing.graph_preprocessor import (
    preprocess_graph
)


REPORT_DIR = Path("app/scanner/reports")

report_files = sorted(
    REPORT_DIR.glob("*.json"),
    key=lambda path: path.stat().st_mtime
)

if not report_files:
    print("No scan reports found.")
    raise SystemExit

latest_report = report_files[-1]

with open(latest_report, "r", encoding="utf-8") as file:
    report = json.load(file)


# Extract NetworkX graph.
graph = extract_rgcn_graph(report)

# Convert graph into numerical features.
result = preprocess_graph(graph)


print("\n========== RGCN GRAPH PREPROCESSING ==========")

print("Total nodes:", result["x"].shape[0])

print("Node feature shape:", result["x"].shape)

print("Edge index shape:", result["edge_index"].shape)

print("Edge type shape:", result["edge_type"].shape)

print("Number of relationship types:",
      len(result["relation_to_id"]))

print("\nNode feature matrix:")
print(result["x"])

print("\nEdge index:")
print(result["edge_index"])

print("\nEdge types:")
print(result["edge_type"])



# Convert NumPy arrays into PyTorch tensors
x = torch.tensor(result["x"], dtype=torch.float32)

edge_index = torch.tensor(
    result["edge_index"],
    dtype=torch.long
)

edge_type = torch.tensor(
    result["edge_type"],
    dtype=torch.long
)

# Prepare dataset
dataset = {
    "x": x,
    "edge_index": edge_index,
    "edge_type": edge_type,
    "node_to_id": result["node_to_id"],
    "relation_to_id": result["relation_to_id"]
}

# Save dataset
os.makedirs("app/ai/datasets", exist_ok=True)

torch.save(
    dataset,
    "app/ai/datasets/rgcn_graph.pt"
)

print("\nRGCN dataset saved successfully!")