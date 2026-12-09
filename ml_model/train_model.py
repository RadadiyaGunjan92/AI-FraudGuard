import os
import re
import warnings
import joblib
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import LinearSVC
from sklearn.calibration import CalibratedClassifierCV
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, classification_report, confusion_matrix,
    brier_score_loss
)

warnings.filterwarnings("ignore")

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATASET_PATH = os.path.join(BASE_DIR, "dataset", "fake_job_postings.csv")
MODEL_DIR = os.path.join(BASE_DIR, "ml_model", "saved_models")
os.makedirs(MODEL_DIR, exist_ok=True)

print("\n==============================================")
print(" AI FRAUDGUARD - CALIBRATED MODEL TRAINING")
print("==============================================\n")

df = pd.read_csv(DATASET_PATH)
print(f"Dataset shape: {df.shape}")

text_columns = [
    "title", "company_profile", "description", "requirements", "benefits",
    "employment_type", "required_experience", "required_education", "industry",
    "function", "location", "department", "salary_range"
]

for col in text_columns:
    if col in df.columns:
        df[col] = df[col].fillna("")

df["combined_text"] = df[text_columns].astype(str).agg(" ".join, axis=1)

def clean_text(text):
    text = str(text).lower()
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"https?://\S+|www\S+", " ", text)
    text = re.sub(r"\S+@\S+", " ", text)
    text = re.sub(r"[^a-zA-Z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()

df["clean_text"] = df["combined_text"].apply(clean_text)
df = df[df["clean_text"].str.len() > 0].copy()
X = df["clean_text"]
y = df["fraudulent"].astype(int)

print("Target distribution:")
print(y.value_counts().to_string())

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.20, random_state=42, stratify=y
)

vectorizer = TfidfVectorizer(
    max_features=50000,
    ngram_range=(1, 2),
    min_df=2,
    max_df=0.95,
    sublinear_tf=True,
    strip_accents="unicode"
)

X_train_tfidf = vectorizer.fit_transform(X_train)
X_test_tfidf = vectorizer.transform(X_test)

print(f"TF-IDF shape: {X_train_tfidf.shape}")

# First compare the base Linear SVM on the holdout set.
base = LinearSVC(class_weight="balanced", random_state=42)
base.fit(X_train_tfidf, y_train)
base_pred = base.predict(X_test_tfidf)

print("\nBase Linear SVM")
print(f"Accuracy : {accuracy_score(y_test, base_pred):.4f}")
print(f"Precision: {precision_score(y_test, base_pred, zero_division=0):.4f}")
print(f"Recall   : {recall_score(y_test, base_pred, zero_division=0):.4f}")
print(f"F1       : {f1_score(y_test, base_pred, zero_division=0):.4f}")
print(confusion_matrix(y_test, base_pred))

# Calibrate the SVM. This converts the SVM margin into an estimated probability.
calibrated = CalibratedClassifierCV(
    estimator=LinearSVC(class_weight="balanced", random_state=42),
    method="sigmoid",
    cv=5,
    n_jobs=-1
)

print("\nTraining calibrated Linear SVM (5-fold sigmoid calibration)...")
calibrated.fit(X_train_tfidf, y_train)

probabilities = calibrated.predict_proba(X_test_tfidf)[:, 1]
predictions = (probabilities >= 0.50).astype(int)

accuracy = accuracy_score(y_test, predictions)
precision = precision_score(y_test, predictions, zero_division=0)
recall = recall_score(y_test, predictions, zero_division=0)
f1 = f1_score(y_test, predictions, zero_division=0)
roc_auc = roc_auc_score(y_test, probabilities)
brier = brier_score_loss(y_test, probabilities)

print("\n==============================================")
print(" CALIBRATED MODEL RESULTS")
print("==============================================")
print(f"Accuracy : {accuracy:.4f}")
print(f"Precision: {precision:.4f}")
print(f"Recall   : {recall:.4f}")
print(f"F1 Score : {f1:.4f}")
print(f"ROC-AUC  : {roc_auc:.4f}")
print(f"Brier    : {brier:.4f}  (lower is better)")
print("\nClassification report:")
print(classification_report(y_test, predictions, target_names=["Genuine", "Fraudulent"], zero_division=0))
print("Confusion matrix:")
print(confusion_matrix(y_test, predictions))

model_path = os.path.join(MODEL_DIR, "fake_job_model.pkl")
vectorizer_path = os.path.join(MODEL_DIR, "tfidf_vectorizer.pkl")
results_path = os.path.join(MODEL_DIR, "model_results.csv")
info_path = os.path.join(MODEL_DIR, "model_info.pkl")

joblib.dump(calibrated, model_path)
joblib.dump(vectorizer, vectorizer_path)

results_df = pd.DataFrame([{
    "Model": "Calibrated Linear SVM",
    "Accuracy": round(accuracy * 100, 2),
    "Precision": round(precision * 100, 2),
    "Recall": round(recall * 100, 2),
    "F1 Score": round(f1 * 100, 2),
    "ROC AUC": round(roc_auc * 100, 2),
    "Brier Score": round(brier, 4),
}])
results_df.to_csv(results_path, index=False)

model_info = {
    "best_model": "Calibrated Linear SVM",
    "model_type": "LinearSVC + CalibratedClassifierCV(sigmoid)",
    "calibration": "5-fold sigmoid",
    "probability_semantics": "calibrated_estimated_probability",
    "fake_threshold": 0.50,
    "suspicious_lower_threshold": 0.35,
    "suspicious_upper_threshold": 0.65,
    "features": text_columns,
    "dataset_size": int(len(df)),
    "train_size": int(len(X_train)),
    "test_size": int(len(X_test)),
    "fraudulent_count": int(y.sum()),
    "genuine_count": int((y == 0).sum()),
    "metrics": {
        "accuracy": float(accuracy),
        "precision": float(precision),
        "recall": float(recall),
        "f1": float(f1),
        "roc_auc": float(roc_auc),
        "brier_score": float(brier),
    },
}
joblib.dump(model_info, info_path)

print("\nSaved:")
print(model_path)
print(vectorizer_path)
print(results_path)
print(info_path)
print("\nTraining completed successfully.")
