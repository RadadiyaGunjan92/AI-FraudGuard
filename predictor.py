from detector.ml_predictor import predict_text


def predict_job(text):
    prediction, score, confidence, risk, probability = predict_text(text)
    messages = {
        "GENUINE": "The calibrated model estimates a lower probability of fraud.",
        "SUSPICIOUS": "The calibrated model found a meaningful level of fraud risk; verify the opportunity before proceeding.",
        "FAKE": "The calibrated model estimates a high probability of fraud. Do not pay fees or share sensitive information.",
    }
    return {
        "label": prediction,
        "fraud_score": score,
        "confidence": confidence,
        "risk_level": risk,
        "fake_probability": probability,
        "message": messages.get(prediction, messages["SUSPICIOUS"]),
        "recommendation": "Verify the employer independently and use the company’s official careers page before applying.",
    }
