import pandas as pd
import torch
import torch.nn.functional as F
import joblib
import os

from sklearn.preprocessing import MinMaxScaler
from .vae_model import VAE


data = pd.read_csv("app/ai/datasets/vae_dataset.csv")

# Keep only numerical features
data = data.select_dtypes(include=["number"])

print("Dataset shape:", data.shape)

scaler = MinMaxScaler()
data = scaler.fit_transform(data)

x = torch.tensor(data, dtype=torch.float32)

# Create model
model = VAE(input_dim=x.shape[1])

optimizer = torch.optim.Adam(model.parameters(), lr=0.001)

# Training
epochs = 100

for epoch in range(epochs):

    reconstructed, mu, logvar = model(x)

    reconstruction_loss = F.mse_loss(
        reconstructed, x, reduction="sum"
    )

    kl_loss = -0.5 * torch.sum(
        1 + logvar - mu.pow(2) - logvar.exp()
    )

    loss = reconstruction_loss + kl_loss

    optimizer.zero_grad()
    loss.backward()
    optimizer.step()

    if (epoch + 1) % 20 == 0:
        print(
            f"Epoch [{epoch + 1}/{epochs}], "
            f"Loss: {loss.item():.4f}"
        )


# Save model and scaler
os.makedirs("app/ai/models", exist_ok=True)

torch.save(
    model.state_dict(),
    "app/ai/models/vae_model.pth"
)

joblib.dump(
    scaler,
    "app/ai/models/vae_scaler.pkl"
)

print("\nVAE training completed!")
print("Model saved successfully.")