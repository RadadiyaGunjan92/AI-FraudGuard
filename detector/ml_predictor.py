import os
import re
from functools import lru_cache

import joblib
from django.conf import settings

MODEL_DIR = os.path.join(settings.BASE_DIR, "ml_model", "saved_models")
MODEL_PATH = os.path.join(MODEL_DIR, "fake_job_model.pkl")
VECTORIZER_PATH = os.path.join(MODEL_DIR, "tfidf_vectorizer.pkl")


@lru_cache(maxsize=1)
def load_model():
    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(f"Model file not found: {MODEL_PATH}")
    if not os.path.exists(VECTORIZER_PATH):
        raise FileNotFoundError(f"Vectorizer file not found: {VECTORIZER_PATH}")
    try:
        return joblib.load(MODEL_PATH), joblib.load(VECTORIZER_PATH)
    except Exception as exc:
        raise RuntimeError(f"Unable to load the saved AI model: {exc}") from exc


def clean_text(text):
    """Normalize inference text consistently with the training pipeline."""
    text = "" if text is None else str(text).lower()
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"https?://\S+|www\S+", " ", text)
    text = re.sub(r"\S+@\S+", " ", text)
    text = re.sub(r"[^a-zA-Z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def _fake_probability(model, features):
    probabilities = model.predict_proba(features)[0]
    classes = list(getattr(model, "classes_", []))
    if 1 in classes:
        return float(probabilities[classes.index(1)])
    if len(probabilities) == 2:
        return float(probabilities[-1])
    return 0.5


def predict_text(text):
    cleaned = clean_text(text)
    if not cleaned:
        return "SUSPICIOUS", 50.0, 0.0, "MEDIUM", 0.5

    model, vectorizer = load_model()
    features = vectorizer.transform([cleaned])
    fake_probability = max(0.0, min(1.0, _fake_probability(model, features)))
    score = fake_probability * 100.0

    if score >= 65:
        prediction, risk = "FAKE", "HIGH"
    elif score >= 35:
        prediction, risk = "SUSPICIOUS", "MEDIUM"
    else:
        prediction, risk = "GENUINE", "LOW"

    confidence = max(fake_probability, 1.0 - fake_probability) * 100.0
    return prediction, round(score, 2), round(confidence, 2), risk, round(fake_probability, 6)
