import torch
import torch.nn.functional as F

from torch_geometric.nn import RGCNConv


class RGCNModel(torch.nn.Module):

    def __init__(
        self,
        input_channels,
        hidden_channels,
        output_channels,
        num_relations
    ):
        super().__init__()

        # First graph convolution layer
        self.conv1 = RGCNConv(
            input_channels,
            hidden_channels,
            num_relations
        )

        # Second graph convolution layer
        self.conv2 = RGCNConv(
            hidden_channels,
            hidden_channels,
            num_relations
        )

        # Final classification layer
        self.classifier = torch.nn.Linear(
            hidden_channels,
            output_channels
        )

    def forward(self, x, edge_index, edge_type):

        # Learn information from neighbouring nodes
        x = self.conv1(x, edge_index, edge_type)
        x = F.relu(x)

        x = self.conv2(x, edge_index, edge_type)
        x = F.relu(x)

        # Generate class scores for each node
        output = self.classifier(x)

        return output