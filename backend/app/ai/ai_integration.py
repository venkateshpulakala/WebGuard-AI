from app.ai.models.rgcn_predictor import predict_vulnerabilities
from app.ai.models.transformer_predictor import predict_severity
from app.ai.models.vae_predictor import detect_anomaly


def integrate_ai_models(report):

    print("\n========== AI/ML ANALYSIS ==========\n")

    ai_results = {}

    # 1. RGCN Prediction
    try:
        print("Running RGCN analysis...")

        ai_results["rgcn_predictions"] = (
            predict_vulnerabilities(report)
        )

    except Exception as error:
        ai_results["rgcn_error"] = str(error)

        print("RGCN Error:", error)

    # 2. Transformer Prediction
    try:
        print("Running Transformer classification...")

        findings = report.get("vulnerabilities", [])

        transformer_results = []

        for finding in findings:

            prediction = predict_severity(finding)

            transformer_results.append({
                "finding": finding.get(
                    "title",
                    finding.get("type", "Unknown Finding")
                ),
                **prediction
            })

        ai_results["transformer_predictions"] = (
            transformer_results
        )

    except Exception as error:
        ai_results["transformer_error"] = str(error)

        print("Transformer Error:", error)

    # 3. VAE Anomaly Detection
    try:
        print("Running VAE anomaly detection...")

        ai_results["vae_anomaly"] = detect_anomaly(report)

    except Exception as error:
        ai_results["vae_error"] = str(error)

        print("VAE Error:", error)

    print("\nAI/ML analysis completed!")

    return ai_results