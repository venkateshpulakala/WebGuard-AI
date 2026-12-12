import torch
import pandas as pd
import numpy as np
import joblib

from pathlib import Path
from .vae_model import VAE
from app.ai.feature_extraction.feature_extractor import extract_vae_features


# File paths
MODEL_PATH = Path("app/ai/models/vae_model.pth")
SCALER_PATH = Path("app/ai/models/vae_scaler.pkl")
DATASET_PATH = Path("app/ai/datasets/vae_dataset.csv")

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")


# Load numerical training features
training_data = pd.read_csv(DATASET_PATH)
training_data = training_data.select_dtypes(include=["number"])

FEATURE_COLUMNS = training_data.columns.tolist()

# Load scaler
scaler = joblib.load(SCALER_PATH)

# Load trained model
model = VAE(input_dim=len(FEATURE_COLUMNS))

model.load_state_dict(
    torch.load(MODEL_PATH, map_location=device)
)

model.to(device)
model.eval()


# Deterministic reconstruction using the latent mean
def reconstruct(data):

    encoded = model.encoder(data)
    mu = model.mu(encoded)

    reconstructed = model.decoder(mu)

    return reconstructed


# Calculate training reconstruction errors
training_scaled = scaler.transform(training_data)

training_tensor = torch.tensor(
    training_scaled,
    dtype=torch.float32
).to(device)

with torch.no_grad():

    reconstructed = reconstruct(training_tensor)

    training_errors = torch.mean(
        (training_tensor - reconstructed) ** 2,
        dim=1
    ).cpu().numpy()


# Provisional anomaly threshold
THRESHOLD = float(
    np.mean(training_errors) +
    3 * np.std(training_errors)
)


def detect_anomaly(report):

    # Extract website scan features
    features = extract_vae_features(report)

    values = [[features[column] for column in FEATURE_COLUMNS]]

    # Normalize features
    scaled_features = scaler.transform(values)

    input_tensor = torch.tensor(
        scaled_features,
        dtype=torch.float32
    ).to(device)

    # Calculate reconstruction error
    with torch.no_grad():

        reconstructed = reconstruct(input_tensor)

        error = torch.mean(
            (input_tensor - reconstructed) ** 2
        ).item()

    return {
        "anomaly_score": round(error, 6),
        "threshold": round(THRESHOLD, 6),
        "is_anomaly": error > THRESHOLD,
        "status": (
            "Potential Anomaly"
            if error > THRESHOLD
            else "Normal Pattern"
        )
    }