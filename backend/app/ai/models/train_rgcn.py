import json
from pathlib import Path

import torch
import torch.nn as nn

from app.ai.feature_extraction.rgcn_feature_extractor import (
    extract_rgcn_graph
)
from app.ai.preprocessing.graph_preprocessor import (
    preprocess_graph
)
from app.ai.models.rgcn_model import RGCNModel


# Severity labels
SEVERITY_TO_ID = {
    "info": 0,
    "low": 1,
    "medium": 2,
    "high": 3,
    "critical": 4
}

# Load latest scan report
REPORT_DIR = Path("app/scanner/reports")

report_files = sorted(
    REPORT_DIR.glob("*.json"),
    key=lambda file: file.stat().st_mtime,
    reverse=True
)

if not report_files:
    raise FileNotFoundError("No scan reports found.")

with open(report_files[0], "r", encoding="utf-8") as file:
    report = json.load(file)


# Build graph
graph = extract_rgcn_graph(report)
data = preprocess_graph(graph)

x = torch.tensor(data["x"], dtype=torch.float32)
edge_index = torch.tensor(data["edge_index"], dtype=torch.long)
edge_type = torch.tensor(data["edge_type"], dtype=torch.long)


# Prepare labels
labels = torch.full(
    (x.shape[0],),
    -100,
    dtype=torch.long
)

for node, attributes in graph.nodes(data=True):

    if attributes.get("node_type") != "vulnerability":
        continue

    severity = str(
        attributes.get("severity", "")
    ).lower()

    if severity in SEVERITY_TO_ID:
        node_id = data["node_to_id"][node]
        labels[node_id] = SEVERITY_TO_ID[severity]


# Create model
model = RGCNModel(
    input_channels=21,
    hidden_channels=32,
    output_channels=5,
    num_relations=14
)

optimizer = torch.optim.Adam(
    model.parameters(),
    lr=0.01
)

criterion = nn.CrossEntropyLoss(ignore_index=-100)


# Train model
model.train()

for epoch in range(100):

    optimizer.zero_grad()

    output = model(x, edge_index, edge_type)

    loss = criterion(output, labels)

    loss.backward()

    optimizer.step()

    if (epoch + 1) % 20 == 0:
        print(
            f"Epoch [{epoch + 1}/100], "
            f"Loss: {loss.item():.4f}"
        )


# Save trained model
MODEL_DIR = Path("app/ai/models")
MODEL_DIR.mkdir(parents=True, exist_ok=True)

torch.save(
    model.state_dict(),
    MODEL_DIR / "rgcn_model.pth"
)

print("\nRGCN training completed!")
print("Training samples:", (labels != -100).sum().item())
print("Model saved successfully.")