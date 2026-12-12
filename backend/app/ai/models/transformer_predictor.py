import torch
from pathlib import Path
from transformers import (
    AutoTokenizer,
    AutoModelForSequenceClassification
)

MODEL_PATH = Path("app/ai/models/transformer_model")

LABELS = {
    0: "Info",
    1: "Low",
    2: "Medium",
    3: "High",
    4: "Critical"
}

device = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)

# Load trained model
tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH)

model = AutoModelForSequenceClassification.from_pretrained(
    MODEL_PATH
)

model.to(device)
model.eval()


def predict_severity(finding):

    text = f"""
    Title: {finding.get('title', finding.get('type', ''))}
    Category: {finding.get('category', finding.get('type', ''))}
    Description: {finding.get('description', '')}
    Evidence: {finding.get('evidence', '')}
    Recommendation: {finding.get('recommendation', '')}
    """

    inputs = tokenizer(
        text,
        return_tensors="pt",
        truncation=True,
        padding=True,
        max_length=128
    )

    inputs = {
        key: value.to(device)
        for key, value in inputs.items()
    }

    with torch.no_grad():

        outputs = model(**inputs)

        probabilities = torch.softmax(
            outputs.logits,
            dim=1
        )

        predicted_class = torch.argmax(
            probabilities,
            dim=1
        ).item()

    return {
        "predicted_severity": LABELS[predicted_class],
        "confidence": round(
            probabilities[0][predicted_class].item() * 100,
            2
        )
    }


if __name__ == "__main__":

    sample_finding = {
        "title": "Missing Security Header",
        "category": "Security Headers",
        "description": "Content-Security-Policy header is missing.",
        "evidence": "CSP header not found in HTTP response.",
        "recommendation": "Configure a suitable Content-Security-Policy."
    }

    result = predict_severity(sample_finding)

    print("\n========== TRANSFORMER PREDICTION ==========")
    print("Predicted severity:", result["predicted_severity"])
    print("Confidence:", result["confidence"], "%")