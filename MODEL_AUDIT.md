# AI FraudGuard — ML/Scanner Audit Notes

## Job/internship text model

The bundled calibrated TF-IDF + Linear SVM model was evaluated against the supplied
`dataset/fake_job_postings.csv` using a stratified 80/20 split (`random_state=42`).
This is a reproducible holdout result on that dataset, not a guarantee for new or
real-world postings.

| Fraud probability threshold | Accuracy | Precision (fraud) | Recall (fraud) | F1 (fraud) | False positives | False negatives |
|---:|---:|---:|---:|---:|---:|---:|
| 0.35 | 99.33% | 95.15% | 90.75% | 92.90% | 8 | 16 |
| 0.50 | 99.33% | 97.45% | 88.44% | 92.73% | 4 | 20 |
| 0.65 | 99.22% | 99.32% | 84.39% | 91.25% | 1 | 27 |

The application uses a three-way triage label: below 35% = GENUINE/low risk,
35–65% = SUSPICIOUS/review, and 65% or above = FAKE/high risk. This is deliberately
more cautious than treating every score as a definitive verdict. A score is a model
estimate, not proof that a posting is genuine or fraudulent.

The inference text normalization was aligned with the training normalization
(strip HTML, remove URLs/emails, remove punctuation, normalize whitespace) to
reduce train/inference preprocessing mismatch.

## URL scanner

The URL scanner is a rule-based indicator system, not a trained classifier and not
a live reputation lookup. Its risk score is a heuristic triage score, not a calibrated
fraud probability. HTTPS does not guarantee safety; absence of HTTPS alone does not
prove fraud. Verify domains independently and avoid paying application/registration
fees. Live domain age, DNS, redirect chain, certificate reputation, and threat-feed
lookups are not claimed by this build.

## OCR scanner

OCR quality depends on image resolution, contrast, language, orientation, and Tesseract
installation. The scanner preprocesses images before extraction, then passes extracted
text to the job/internship text model. It is intended to assess job/internship posting
images, not arbitrary identity cards, certificates, or every kind of document. If text
is missing or badly extracted, review the OCR text before relying on the prediction.

## Verification limits

- The supplied dataset is highly imbalanced (17,014 genuine vs 866 fraudulent samples).
- A high holdout score on this dataset does not guarantee the same score on current scams.
- Use newer, independently labelled examples and monitor false positives/negatives before
  claiming production accuracy.
- Django runtime checks could not be performed in this execution environment because
  Django is not installed here. Python syntax and the standalone URL-analysis checks
  are run when packaging.
