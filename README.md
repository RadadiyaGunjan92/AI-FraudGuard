# AI Fake Job & Internship Detection System (AI FraudGuard)

A Django-based application for detecting potentially fraudulent job/internship postings using a calibrated TF-IDF + Linear SVM model, URL security heuristics, OCR document analysis, history, analytics, and admin tools.

## Quick setup (Windows)

1. Open a terminal in this project folder.
2. Create a fresh virtual environment:
   `python -m venv venv`
3. Activate it:
   `venv\\Scripts\\activate`
4. Install dependencies:
   `python -m pip install --upgrade pip`
   `pip install -r requirements.txt`
5. Apply migrations:
   `python manage.py migrate`
6. Create an admin account if required:
   `python manage.py createsuperuser`
7. Start the server:
   `python manage.py runserver`
8. Open `http://127.0.0.1:8000/`.

## Important: existing database

The supplied `db.sqlite3` is already aligned with the current report model. If you replace it with an older database that still contains `reports_report.report_file`, run:

`python manage.py migrate`

The included `reports/0002_report_metadata_and_file.py` migration renames the old field and adds the report metadata needed by Report History.

## AI model

The trained model is already included in `ml_model/saved_models/`:

- `fake_job_model.pkl`
- `tfidf_vectorizer.pkl`
- `model_info.pkl`
- `model_results.csv`

If you want to retrain it, run:

`python ml_model/train_model.py`

## OCR setup

OCR requires Tesseract OCR to be installed separately. The application checks:

1. `TESSERACT_CMD` from the environment/settings,
2. `tesseract` available on PATH,
3. common Windows Tesseract installation paths.

If Tesseract is unavailable, the OCR page displays a clear setup error instead of crashing.

## Main functionality

- User registration/login/logout
- Job/internship fraud analysis with AI probability, risk, and explainable flags
- URL security scanner
- OCR image upload + text extraction + AI analysis
- Combined prediction history with search and filters
- Individual and bulk history deletion
- Reports & analytics
- CSV and PDF export
- Persistent Report History with View/Download links
- User profile editing and password change
- Staff-only admin dashboard and deletion controls

## Database options

SQLite is the default and easiest option for running the project locally. Django migrations create the required tables; no SQL dump is required.

### SQLite setup (recommended)
1. Copy `.env.example` to `.env` only if you need custom settings; the default configuration uses SQLite.
2. Run `python manage.py migrate`.
3. Run `python manage.py createsuperuser` if you need an administrator account.
4. Start with `python manage.py runserver`.

### Optional MySQL setup
1. Install MySQL Server 8.x and create a database such as `AI_FraudGuard_DB`.
2. Copy `.env.example` to `.env`, set `DB_ENGINE=mysql`, and enter your own database/user/password/host values.
3. Run `python manage.py migrate` to create the schema in MySQL.
4. Start with `python manage.py runserver`.

A MySQL SQL dump is not included in this ZIP. Do not place real database passwords in source control or share them in project ZIP files.


## Troubleshooting

If Django says that model changes are not reflected in migrations, run:

```text
python manage.py makemigrations
python manage.py migrate
python manage.py check
```

Keep the matching migration files in each app. Do not delete migration history from an existing database.

For OCR, Tesseract must be installed separately. The rest of the application (job AI, URL scanner, history, analytics and report generation) does not require Tesseract.


## Final UI/theme behavior

- Global light/dark mode is available on the public landing/auth header and the authenticated application header.
- The selected theme is persisted in browser localStorage and is restored on every page.
- Logo + AI FraudGuard name stay on the left; the theme control is on the right.
- Global UI transitions use a 500ms easing layer across pages/components.
- Responsive navigation and mobile layout remain enabled.

## Refresh the controlled demo data

The project includes a safe management command that **does not delete any users**. It removes existing JobPosting/Prediction/FraudFlag, URLScan and OCRScan records, removes their old OCR media, and creates exactly 3 demo records in each scanner: one GENUINE, one SUSPICIOUS and one FAKE.

Run this against the same database configured in `.env` (for the current setup this is `AI_FraudGuard_DB`):

```text
python manage.py seed_demo_data
```

The command prefers the existing `demo_user`; otherwise it uses the first active non-staff user. If no normal user exists, it creates `demo_user` with `DemoUser@123`. Existing users are never deleted.

After seeding, verify: 

```text
python manage.py shell
```

```python
from detector.models import Prediction
from url_scanner.models import URLScan
from ocr_scanner.models import OCRScan
print(Prediction.objects.count())
print(URLScan.objects.count())
print(OCRScan.objects.count())
```

Expected counts for the refreshed demo set are `3`, `3`, and `3`.


## Model evaluation and limitations

See [MODEL_AUDIT.md](MODEL_AUDIT.md) for reproducible holdout metrics, threshold trade-offs, and scanner limitations. URL scanning uses heuristic indicators rather than a live threat-intelligence service. OCR first extracts text and then analyzes job/internship posting content; it is not a general-purpose document authenticity verifier.
