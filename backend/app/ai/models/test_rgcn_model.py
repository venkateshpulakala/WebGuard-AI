import torch

from app.ai.models.rgcn_model import RGCNModel


# Load prepared graph dataset
dataset = torch.load(
    "app/ai/datasets/rgcn_graph.pt",
    map_location="cpu",
    weights_only=True
)

x = dataset["x"]
edge_index = dataset["edge_index"]
edge_type = dataset["edge_type"]

# Model configuration
model = RGCNModel(
    input_channels=21,
    hidden_channels=32,
    output_channels=5,
    num_relations=14
)

# Evaluation mode
model.eval()

# Generate predictions without training
with torch.no_grad():

    predictions = model(
        x,
        edge_index,
        edge_type
    )

print("\n========== RGCN MODEL TEST ==========")

print("Input node features:", x.shape)
print("Graph connections:", edge_index.shape)
print("Model output shape:", predictions.shape)

# Vulnerability nodes use feature index 5
vulnerability_mask = x[:, 5] == 1

print(
    "Vulnerability nodes:",
    vulnerability_mask.sum().item()
)

print(
    "Vulnerability prediction shape:",
    predictions[vulnerability_mask].shape
)

print("\nRGCN model executed successfully!")