import csv
from pathlib import Path

import torch
from torch.utils.data import Dataset, DataLoader
from transformers import (
    AutoTokenizer,
    AutoModelForSequenceClassification
)

# Paths
DATASET_PATH = Path("app/ai/datasets/transformer_dataset.csv")
MODEL_PATH = Path("app/ai/models/transformer_model")

# Model
MODEL_NAME = "distilbert-base-uncased"

# Severity labels
LABELS = {
    "info": 0,
    "low": 1,
    "medium": 2,
    "high": 3,
    "critical": 4
}


# Load dataset
records = []

with open(DATASET_PATH, "r", encoding="utf-8") as file:

    reader = csv.DictReader(file)

    for row in reader:

        text = row["text"].strip()
        severity = row["label"].lower()

        if text and severity in LABELS:
            records.append({
                "text": text,
                "label": LABELS[severity]
            })

if not records:
    raise ValueError("No valid training records found.")


# Tokenizer
tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)


# Dataset class
class VulnerabilityDataset(Dataset):

    def __init__(self, records):

        self.texts = [item["text"] for item in records]
        self.labels = [item["label"] for item in records]

    def __len__(self):
        return len(self.texts)

    def __getitem__(self, index):

        encoding = tokenizer(
            self.texts[index],
            padding="max_length",
            truncation=True,
            max_length=128,
            return_tensors="pt"
        )

        return {
            "input_ids": encoding["input_ids"].squeeze(0),
            "attention_mask": encoding["attention_mask"].squeeze(0),
            "labels": torch.tensor(
                self.labels[index],
                dtype=torch.long
            )
        }


dataset = VulnerabilityDataset(records)

loader = DataLoader(
    dataset,
    batch_size=4,
    shuffle=True
)


# Load Transformer model
model = AutoModelForSequenceClassification.from_pretrained(
    MODEL_NAME,
    num_labels=5
)

device = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)

model.to(device)

optimizer = torch.optim.AdamW(
    model.parameters(),
    lr=2e-5
)


# Training
model.train()

for epoch in range(3):

    total_loss = 0

    for batch in loader:

        batch = {
            key: value.to(device)
            for key, value in batch.items()
        }

        optimizer.zero_grad()

        output = model(**batch)

        loss = output.loss

        loss.backward()

        optimizer.step()

        total_loss += loss.item()

    print(
        f"Epoch [{epoch + 1}/3], "
        f"Loss: {total_loss / len(loader):.4f}"
    )


# Save model
MODEL_PATH.mkdir(parents=True, exist_ok=True)

model.save_pretrained(MODEL_PATH)
tokenizer.save_pretrained(MODEL_PATH)

print("\nTransformer training completed!")
print("Training records:", len(records))
print("Model saved at:", MODEL_PATH)