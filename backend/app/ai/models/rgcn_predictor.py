import json
import torch
from pathlib import Path

from app.ai.models.rgcn_model import RGCNModel
from app.ai.feature_extraction.rgcn_feature_extractor import extract_rgcn_graph
from app.ai.preprocessing.graph_preprocessor import (
    preprocess_graph,
    get_node_type
)


REPORT_DIR = Path("app/scanner/reports")
MODEL_PATH = Path("app/ai/models/rgcn_model.pth")

SEVERITY_LABELS = {
    0: "Info",
    1: "Low",
    2: "Medium",
    3: "High",
    4: "Critical"
}

device = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)


def predict_vulnerabilities(report):

    # Build knowledge graph
    graph = extract_rgcn_graph(report)

    # Preprocess graph
    data = preprocess_graph(graph)

    x = torch.tensor(data["x"], dtype=torch.float32).to(device)

    edge_index = torch.tensor(
        data["edge_index"], dtype=torch.long
    ).to(device)

    edge_type = torch.tensor(
        data["edge_type"], dtype=torch.long
    ).to(device)

    # Load trained model
    model = RGCNModel(
        input_channels=21,
        hidden_channels=32,
        output_channels=5,
        num_relations=14
    ).to(device)

    model.load_state_dict(
        torch.load(MODEL_PATH, map_location=device)
    )

    model.eval()

    predictions = []

    with torch.no_grad():

        outputs = model(x, edge_index, edge_type)

        probabilities = torch.softmax(outputs, dim=1)

        for node, attributes in graph.nodes(data=True):

            if get_node_type(node, attributes) != "vulnerability":
                continue

            node_id = data["node_to_id"][node]

            predicted_class = torch.argmax(
                probabilities[node_id]
            ).item()

            confidence = probabilities[
                node_id, predicted_class
            ].item() * 100

            predictions.append({
                "finding": attributes.get(
                    "title",
                    attributes.get("type", str(node))
                ),
                "original_severity": attributes.get(
                    "severity", "Unknown"
                ),
                "predicted_severity": SEVERITY_LABELS[
                    predicted_class
                ],
                "confidence": round(confidence, 2)
            })

    return predictions


if __name__ == "__main__":

    reports = list(REPORT_DIR.glob("*.json"))

    if not reports:
        raise FileNotFoundError("No scan reports found!")

    latest_report = max(
        reports,
        key=lambda file: file.stat().st_mtime
    )

    with open(latest_report, "r", encoding="utf-8") as file:
        report = json.load(file)

    results = predict_vulnerabilities(report)

    print("\n========== RGCN PREDICTIONS ==========")

    for result in results:
        print("\nFinding:", result["finding"])
        print("Original severity:", result["original_severity"])
        print("Predicted severity:", result["predicted_severity"])
        print("Confidence:", result["confidence"], "%")