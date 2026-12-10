# 🛡️ AI FraudGuard
### AI-Powered Fake Job & Internship Detection System

AI FraudGuard is a Django-based web application designed to identify potentially fraudulent job and internship opportunities using Machine Learning, URL security heuristics, and OCR-based text extraction.

The system analyzes job descriptions, application URLs, and uploaded documents to help users identify suspicious opportunities and make safer career decisions.

---

## 📌 Project Overview

AI FraudGuard combines Machine Learning and rule-based security analysis to evaluate job and internship opportunities.

It uses a calibrated TF-IDF + Linear SVM model for job description classification, URL security heuristics for suspicious link analysis, and OCR technology to extract text from uploaded images for further AI analysis.

The application also provides prediction history, analytics, report generation, and administrative tools.

---

## ✨ Key Features

### 1. AI-Based Job & Internship Detection
- Machine Learning-based job description analysis.
- TF-IDF feature extraction.
- Calibrated Linear SVM classification.
- Fraud probability and risk-level assessment.
- Explainable positive and negative fraud indicators.
- Genuine, Suspicious, and Fake classifications.

### 2. URL Security Scanner
- URL security analysis using heuristic indicators.
- Detection of suspicious URL patterns.
- HTTPS and domain-related checks.
- Risk score and security assessment.
- Explanation of detected risk indicators.

### 3. OCR Document & Image Analysis
- Upload images for OCR text extraction.
- Extract text from supported image formats.
- Analyze extracted job and internship content using AI.
- Display extracted text and analysis results.
- Clear setup error handling when Tesseract is unavailable.

### 4. User Management
- User registration and authentication.
- Login and logout.
- User profile editing.
- Password change functionality.

### 5. Dashboard & Analytics
- User dashboard with prediction statistics.
- Genuine, Suspicious, and Fake analysis overview.
- Recent prediction records.
- Admin dashboard for staff users.

### 6. Prediction History
- Combined job, URL, and OCR prediction history.
- Search and filtering options.
- Individual and bulk history deletion.

### 7. Reports & Export
- Report generation.
- CSV and PDF export.
- Persistent Report History.
- View and Download report functionality.

### 8. Administration
- Staff-only administrative dashboard.
- Administrative deletion controls.
- User and application management features.

---

## 🖥️ Project Screenshots

Application screenshots are available in the `SS/` folder.

### Authentication
![Login Page](<SS/login page.png>)

### User Dashboard
![User Dashboard](<SS/user dashboard.png>)

### AI Job Prediction
![Job Prediction](<SS/job prediction.png>)

### URL Security Scanner
![URL Scanner Result](<SS/url result.png>)

### OCR Scanner
![OCR Extracted Text](<SS/ocr extracted.png>)

### Admin Dashboard
![Admin Dashboard](<SS/admin dashboard.png>)

### Reports
![Report History](<SS/report history.png>)

---

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Backend | Python, Django |
| Frontend | HTML, CSS, JavaScript |
| Machine Learning | Scikit-learn |
| Feature Extraction | TF-IDF |
| Classification | Calibrated Linear SVM |
| OCR | Tesseract OCR |
| Database | SQLite / MySQL |
| Reporting | CSV and PDF |
| Development Tools | VS Code, Git, GitHub |

---

## 🤖 Machine Learning Approach

The project uses a calibrated TF-IDF + Linear SVM pipeline for job and internship fraud detection.

### Model Components
- Text preprocessing
- TF-IDF vectorization
- Linear Support Vector Machine
- Probability calibration
- Risk classification
- Explainable fraud indicators

### Classification Categories
- **GENUINE:** Lower-risk opportunity according to the model.
- **SUSPICIOUS:** Opportunity requiring additional verification.
- **FAKE:** Opportunity identified as potentially fraudulent.

The model's probability and classification are indicators based on the available training data, not guaranteed proof of fraud.

For reproducible evaluation metrics, threshold trade-offs, and model limitations, see [MODEL_AUDIT.md](MODEL_AUDIT.md).

---

## 📂 Project Structure

```text
AI-FraudGuard/
│
├── accounts/
├── dashboard/
├── detector/
├── url_scanner/
├── ocr_scanner/
├── reports/
├── ml_model/
│   └── saved_models/
│       ├── fake_job_model.pkl
│       ├── tfidf_vectorizer.pkl
│       ├── model_info.pkl
│       └── model_results.csv
│
├── templates/
├── static/
├── media/
├── SS/
├── reports/
├── manage.py
├── requirements.txt
├── .env.example
├── .gitignore
├── MODEL_AUDIT.md
└── README.md
```

*Note: This is a simplified overview. Refer to the actual repository for the complete folder structure.*

---

## ⚙️ Installation & Setup

### Prerequisites

- Python installed on your system.
- Git.
- Tesseract OCR (required for OCR functionality).
- MySQL Server 8.x (only if using MySQL).

### Step 1: Clone the Repository

```bash
git clone https://github.com/RadadiyaGunjan92/AI-FraudGuard.git
```

### Step 2: Navigate to the Project Folder

```bash
cd AI-FraudGuard
```

### Step 3: Create a Virtual Environment

```bash
python -m venv venv
```

### Step 4: Activate the Virtual Environment

**Windows PowerShell:**

```powershell
venv\Scripts\Activate.ps1
```

### Step 5: Install Dependencies

```bash
python -m pip install --upgrade pip
```

```bash
pip install -r requirements.txt
```

### Step 6: Apply Database Migrations

```bash
python manage.py migrate
```

### Step 7: Create an Administrator Account

```bash
python manage.py createsuperuser
```

### Step 8: Start the Development Server

```bash
python manage.py runserver
```

Open your browser and visit:

http://127.0.0.1:8000/

---

## 🗄️ Database Configuration

AI FraudGuard supports SQLite as the default database and MySQL as an optional database backend.

### SQLite Setup (Recommended)

SQLite is the default and easiest option for running the project locally.

1. Copy `.env.example` to `.env` only if custom settings are required.
2. The default configuration uses SQLite.
3. Apply migrations:

```bash
python manage.py migrate
```

4. Create an administrator account if required:

```bash
python manage.py createsuperuser
```

5. Start the development server:

```bash
python manage.py runserver
```

Django migrations create the required database tables. No SQL dump is required.

### Optional MySQL Setup

1. Install MySQL Server 8.x.
2. Create a database, for example `AI_FraudGuard_DB`.
3. Copy `.env.example` to `.env`.
4. Configure the following environment variables with your own database credentials:

```env
DB_ENGINE=mysql
```

Configure the database name, username, password, and host according to your local MySQL installation.

5. Apply migrations:

```bash
python manage.py migrate
```

6. Start the development server:

```bash
python manage.py runserver
```

A MySQL SQL dump is not included in this repository.

**Security Note:** Never upload real database passwords, secret keys, or private credentials to GitHub.

---

## 🧠 AI Model Files

The trained model is included in:

`ml_model/saved_models/`

Available files:

- `fake_job_model.pkl`
- `tfidf_vectorizer.pkl`
- `model_info.pkl`
- `model_results.csv`

### Retrain the Model

To retrain the model using the available training data, run:

```bash
python ml_model/train_model.py
```

See [MODEL_AUDIT.md](MODEL_AUDIT.md) for model evaluation details and limitations.

---

## 📄 OCR Setup

OCR functionality requires Tesseract OCR to be installed separately.

The application checks for Tesseract in the following order:

1. `TESSERACT_CMD` from environment/settings.
2. Tesseract available on the system PATH.
3. Common Windows Tesseract installation paths.

If Tesseract is unavailable, the OCR page displays a clear setup error instead of crashing.

The rest of the application, including job AI detection, URL scanning, history, analytics, and report generation, does not require Tesseract.

---

## 🔄 Refresh Demo Data

The project includes a Django management command:

```bash
python manage.py seed_demo_data
```

This command refreshes controlled demo records without deleting existing users.

It removes existing JobPosting/Prediction/FraudFlag, URLScan, and OCRScan records, removes their old OCR media, and creates exactly three demo records in each scanner:

- One GENUINE
- One SUSPICIOUS
- One FAKE

The command prefers an existing `demo_user`; otherwise, it uses the first active non-staff user.

If no normal user exists, it creates `demo_user` with the configured default demo password `DemoUser@123`.

**Important:** This demo credential is for local demonstration only. Change it immediately and never use it in a production environment. Do not expose demo credentials publicly.

### Verify Demo Records

Run:

```bash
python manage.py shell
```

Then:

```python
from detector.models import Prediction
from url_scanner.models import URLScan
from ocr_scanner.models import OCRScan

print(Prediction.objects.count())
print(URLScan.objects.count())
print(OCRScan.objects.count())
```

Expected counts for the refreshed demo set:

```text
3
3
3
```

**Warning:** Run this command only when you intend to refresh the controlled demo data, because it removes existing scanner records.

---

## 🔧 Important: Existing Database & Migrations

The supplied `db.sqlite3` is already aligned with the current report model.

If you replace it with an older database that still contains `reports_report.report_file`, run:

```bash
python manage.py migrate
```

The included migration:

`reports/0002_report_metadata_and_file.py`

renames the old field and adds the report metadata required by Report History.

Keep the matching migration files in each Django app. Do not delete migration history from an existing database.

---

## 🐛 Troubleshooting

### Migration Issues

If Django reports that model changes are not reflected in migrations, run:

```bash
python manage.py makemigrations
python manage.py migrate
python manage.py check
```

### OCR Not Working

- Verify that Tesseract OCR is installed.
- Check the `TESSERACT_CMD` configuration.
- Ensure Tesseract is available through PATH or a supported Windows installation path.

### Database Connection Issues

- Verify database configuration in `.env`.
- Ensure the MySQL server is running when using MySQL.
- Confirm that the configured database exists.
- Run migrations against the intended database.

---

## 🎨 UI & Theme Features

- Global light and dark mode.
- Theme persistence using browser localStorage.
- Consistent navigation across public and authenticated pages.
- Logo and AI FraudGuard branding.
- Responsive navigation and mobile layout.
- Smooth UI transitions using a 500ms easing layer.

---

## 📊 Model Evaluation & Limitations

See [MODEL_AUDIT.md](MODEL_AUDIT.md) for:

- Reproducible holdout evaluation metrics.
- Threshold trade-offs.
- Model performance analysis.
- Scanner limitations.

### Important Limitations

- Model predictions depend on the available training data.
- A high or low fraud probability does not guarantee the actual authenticity of an opportunity.
- URL scanning uses heuristic indicators rather than a live threat-intelligence service.
- OCR extracts text and analyzes job/internship content; it is not a general-purpose document authenticity verifier.
- Users should independently verify employers and job offers before sharing sensitive information.

---

## 🚀 Future Enhancements

- Improved model evaluation and training datasets.
- Enhanced fraud detection techniques.
- Additional URL security checks.
- Improved OCR processing.
- Enhanced analytics and reporting.
- Further UI and user experience improvements.

---

## 👩‍💻 Author

**Gunjan Radadiya**

MCA Student | Python Django Developer

GitHub: [RadadiyaGunjan92](https://github.com/RadadiyaGunjan92)

---

## ⚠️ Disclaimer

AI FraudGuard is an educational project developed for academic and learning purposes.

Its predictions are informational risk indicators and should not be treated as definitive proof of job or internship authenticity.

Always verify employers, recruiters, and opportunities through trusted sources before sharing personal or financial information.

---

⭐ If you find this project useful, consider giving the repository a star!
