# import os
# import shutil

# from django.contrib import messages
# from django.contrib.auth.decorators import login_required
# from django.shortcuts import render, redirect
# from django.conf import settings

# from .forms import OCRUploadForm
# from .models import OCRScan
# from predictor import predict_job


# def normalize_ocr_result(label):
#     label = str(label or "").strip().upper()
#     if label in {"GENUINE", "SAFE", "LEGITIMATE", "LEGITIMATE JOB POSTING"}:
#         return "GENUINE"
#     if label in {"SUSPICIOUS", "REVIEW", "WARNING"}:
#         return "SUSPICIOUS"
#     if label in {"FAKE", "FRAUD", "FRAUDULENT", "FRAUDULENT JOB POSTING", "DANGEROUS"}:
#         return "FAKE"
#     return "SUSPICIOUS"


# def get_risk_level(score):
#     score = float(score or 0)
#     if score < 30:
#         return "LOW"
#     if score < 70:
#         return "MEDIUM"
#     return "HIGH"


# def _configure_tesseract(pytesseract):
#     configured = getattr(settings, "TESSERACT_CMD", "").strip()
#     candidates = [configured] if configured else []
#     which = shutil.which("tesseract")
#     if which:
#         candidates.append(which)
#     candidates.extend([
#         r"C:\Program Files\Tesseract-OCR\tesseract.exe",
#         r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
#     ])
#     for candidate in candidates:
#         if candidate and os.path.isfile(candidate):
#             pytesseract.pytesseract.tesseract_cmd = candidate
#             return candidate
#     return None


# @login_required
# def scan_document(request):
#     form = OCRUploadForm(request.POST or None, request.FILES or None)
#     result = None

#     if request.method == "POST" and form.is_valid():
#         image = form.cleaned_data["image"]
#         scan = OCRScan.objects.create(user=request.user, image=image)

#         try:
#             import pytesseract
#             from PIL import Image, ImageOps

#             if not _configure_tesseract(pytesseract):
#                 raise RuntimeError(
#                     "Tesseract OCR is not installed. Install Tesseract OCR or set TESSERACT_CMD in your .env file."
#                 )

#             with Image.open(scan.image.path) as original:
#                 img = ImageOps.exif_transpose(original).convert("RGB")
#                 extracted_text = pytesseract.image_to_string(img, lang="eng").strip()

#             scan.extracted_text = extracted_text

#             if not extracted_text:
#                 scan.prediction = "SUSPICIOUS"
#                 scan.fraud_score = 50.0
#                 scan.save(update_fields=["extracted_text", "prediction", "fraud_score"])
#                 messages.warning(request, "No readable text was detected. Try a clearer screenshot.")
#             else:
#                 prediction_result = predict_job(extracted_text)
#                 scan.prediction = normalize_ocr_result(prediction_result.get("label"))
#                 scan.fraud_score = float(prediction_result.get("fraud_score", 50))
#                 scan.save(update_fields=["extracted_text", "prediction", "fraud_score"])
#                 messages.success(request, "Job posting analyzed successfully.")

#             result = scan

#         except Exception as exc:
#             scan.extracted_text = scan.extracted_text or ""
#             scan.prediction = "SUSPICIOUS"
#             scan.fraud_score = 50.0
#             scan.save(update_fields=["extracted_text", "prediction", "fraud_score"])
#             messages.error(request, str(exc))
#             result = scan

#     return render(request, "ocr_scanner/scanner.html", {"form": form, "result": result})


# @login_required
# def ocr_result(request, scan_id):
#     scan = OCRScan.objects.filter(id=scan_id, user=request.user).first()
#     if scan is None:
#         messages.error(request, "This OCR record is no longer available.")
#         return redirect("analysis_history")
#     result = normalize_ocr_result(scan.prediction)
#     risk_level = get_risk_level(scan.fraud_score)

#     if result == "GENUINE":
#         message = "This job or internship opportunity appears to be genuine."
#         recommendation = "The posting appears relatively safe, but always verify the company and recruiter before applying."
#     elif result == "FAKE":
#         message = "This job or internship opportunity appears to be fraudulent."
#         recommendation = "Avoid sharing personal or financial information and do not pay registration, training, or security fees."
#     else:
#         message = "This job or internship opportunity contains suspicious indicators and requires further verification."
#         recommendation = "Verify the company, recruiter, website and application details before proceeding."

#     return render(request, "ocr_scanner/result.html", {
#         "scan": scan,
#         "result": result,
#         "risk_level": risk_level,
#         "message": message,
#         "recommendation": recommendation,
#     })




import os
import re
import shutil

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.conf import settings

from .forms import OCRUploadForm
from .models import OCRScan
from predictor import predict_job


import pytesseract

pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

# Tamaro baki no existing OCR code ahi rehva do



def normalize_ocr_result(label):
    label = str(label or "").strip().upper()

    if label in {
        "GENUINE",
        "SAFE",
        "LEGITIMATE",
        "LEGITIMATE JOB POSTING",
    }:
        return "GENUINE"

    if label in {
        "SUSPICIOUS",
        "REVIEW",
        "WARNING",
    }:
        return "SUSPICIOUS"

    if label in {
        "FAKE",
        "FRAUD",
        "FRAUDULENT",
        "FRAUDULENT JOB POSTING",
        "DANGEROUS",
    }:
        return "FAKE"

    return "SUSPICIOUS"


def get_risk_level(score):
    score = float(score or 0)

    if score < 30:
        return "LOW"

    if score < 70:
        return "MEDIUM"

    return "HIGH"


def _configure_tesseract(pytesseract):
    configured = getattr(settings, "TESSERACT_CMD", "").strip()

    candidates = [configured] if configured else []

    which = shutil.which("tesseract")

    if which:
        candidates.append(which)

    candidates.extend([
        r"C:\Program Files\Tesseract-OCR\tesseract.exe",
        r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
    ])

    for candidate in candidates:
        if candidate and os.path.isfile(candidate):
            pytesseract.pytesseract.tesseract_cmd = candidate
            return candidate

    return None


# ---------------------------------------------------------
# OCR DETAIL EXTRACTION
# ---------------------------------------------------------

def clean_value(value):
    if not value:
        return ""

    value = str(value).strip()

    value = re.sub(r"\s+", " ", value)

    return value.strip(" :-|")


def extract_email(text):
    matches = re.findall(
        r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
        text,
        re.IGNORECASE,
    )

    return matches[0] if matches else ""


def extract_phone(text):
    patterns = [
        r"(?:\+91[\s-]?)?[6-9]\d{9}",
        r"(?:\+91[\s-]?)?\d{5}[\s-]\d{5}",
        r"\b\d{3}[\s-]\d{3}[\s-]\d{4}\b",
    ]

    for pattern in patterns:
        match = re.search(pattern, text)

        if match:
            return clean_value(match.group(0))

    return ""


def extract_urls(text):
    matches = re.findall(
        r"(?:https?://|www\.)[^\s<>\"]+",
        text,
        re.IGNORECASE,
    )

    cleaned = []

    for url in matches:
        url = url.rstrip(".,;:)]}")

        if url not in cleaned:
            cleaned.append(url)

    return cleaned


def extract_salary(text):
    patterns = [
        r"(?:₹|rs\.?|inr)\s?[\d,]+(?:\.\d+)?(?:\s?(?:per|/)\s?(?:month|month|year|annum|day))?",
        r"[\d,]+(?:\.\d+)?\s?(?:lpa|lac|lakhs?|k)\b",
        r"(?:salary|stipend|package|ctc)\s*[:\-]?\s*₹?\s?[\d,]+(?:\.\d+)?(?:\s?(?:lpa|lac|lakhs?|k|per month|monthly))?",
    ]

    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)

        if match:
            return clean_value(match.group(0))

    return ""


def find_labeled_value(text, labels):
    lines = [
        clean_value(line)
        for line in text.splitlines()
        if clean_value(line)
    ]

    for index, line in enumerate(lines):
        lower_line = line.lower()

        for label in labels:
            label_lower = label.lower()

            # Example:
            # Company: ABC Technologies
            # Company Name - ABC Technologies
            match = re.search(
                rf"{re.escape(label_lower)}\s*[:\-]\s*(.+)",
                lower_line,
                re.IGNORECASE,
            )

            if match:
                original_match = re.search(
                    rf"{re.escape(label)}\s*[:\-]\s*(.+)",
                    line,
                    re.IGNORECASE,
                )

                if original_match:
                    return clean_value(original_match.group(1))

            # Label and value on separate lines
            if lower_line.rstrip(":").strip() == label_lower:
                if index + 1 < len(lines):
                    return clean_value(lines[index + 1])

    return ""


def extract_company(text):
    value = find_labeled_value(
        text,
        [
            "company",
            "company name",
            "organization",
            "organisation",
            "employer",
            "employer name",
        ],
    )

    if value:
        return value

    # Common company-name patterns
    patterns = [
        r"(?:at|@)\s+([A-Z][A-Za-z0-9&.,' -]{2,60})",
        r"([A-Z][A-Za-z0-9&.,' -]{2,50})\s+(?:Pvt\.?\s*Ltd|Private Limited|Ltd\.?|Limited|Inc\.?)",
    ]

    for pattern in patterns:
        match = re.search(pattern, text)

        if match:
            return clean_value(match.group(1))

    return ""


def extract_job_title(text):
    value = find_labeled_value(
        text,
        [
            "job title",
            "job role",
            "role",
            "position",
            "designation",
            "internship role",
            "internship title",
        ],
    )

    if value:
        return value

    common_roles = [
        "Python Developer",
        "Python Intern",
        "Software Developer",
        "Software Engineer",
        "Web Developer",
        "Full Stack Developer",
        "Frontend Developer",
        "Backend Developer",
        "Java Developer",
        "Java Intern",
        "Data Analyst",
        "Data Science Intern",
        "Machine Learning Intern",
        "AI Intern",
        "Marketing Intern",
        "HR Intern",
        "Graphic Designer",
        "UI/UX Designer",
        "Cyber Security Intern",
    ]

    text_lower = text.lower()

    for role in common_roles:
        if role.lower() in text_lower:
            return role

    return ""


def extract_location(text):
    value = find_labeled_value(
        text,
        [
            "location",
            "job location",
            "work location",
            "office location",
            "place",
            "city",
        ],
    )

    if value:
        return value

    cities = [
        "Ahmedabad",
        "Gandhinagar",
        "Vadodara",
        "Surat",
        "Rajkot",
        "Mumbai",
        "Pune",
        "Bangalore",
        "Bengaluru",
        "Hyderabad",
        "Chennai",
        "Delhi",
        "New Delhi",
        "Noida",
        "Gurgaon",
        "Gurugram",
        "Kolkata",
        "Jaipur",
        "Indore",
        "Remote",
        "Work From Home",
    ]

    text_lower = text.lower()

    for city in cities:
        if city.lower() in text_lower:
            return city

    return ""


def extract_date(text):
    patterns = [
        r"\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b",
        r"\b\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{2,4}\b",
        r"\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{1,2},?\s+\d{2,4}\b",
    ]

    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)

        if match:
            return clean_value(match.group(0))

    return ""


def extract_document_details(text):
    """
    Extract common job/internship details from OCR text.

    This is intentionally heuristic and does not change
    the existing ML prediction logic.
    """

    urls = extract_urls(text)

    details = {
        "company_name": extract_company(text),
        "job_title": extract_job_title(text),
        "email": extract_email(text),
        "phone": extract_phone(text),
        "website": urls[0] if urls else "",
        "location": extract_location(text),
        "salary": extract_salary(text),
        "date": extract_date(text),
    }

    return details


# ---------------------------------------------------------
# SCAN
# ---------------------------------------------------------

@login_required
def scan_document(request):
    form = OCRUploadForm(
        request.POST or None,
        request.FILES or None
    )

    result = None

    if request.method == "POST" and form.is_valid():

        image = form.cleaned_data["image"]

        scan = OCRScan.objects.create(
            user=request.user,
            image=image
        )

        try:
            import pytesseract

            from PIL import Image, ImageOps, ImageEnhance, ImageFilter

            if not _configure_tesseract(pytesseract):
                raise RuntimeError(
                    "Tesseract OCR is not installed. "
                    "Install Tesseract OCR or set TESSERACT_CMD "
                    "in your .env file."
                )

            with Image.open(scan.image.path) as original:

                img = ImageOps.exif_transpose(
                    original
                ).convert("RGB")

                # Improve OCR readability
                img = ImageOps.grayscale(img)

                # Upscale smaller screenshots
                width, height = img.size

                if width < 1600:
                    ratio = 1600 / max(width, 1)

                    img = img.resize(
                        (
                            int(width * ratio),
                            int(height * ratio)
                        )
                    )

                # Improve contrast/sharpness
                img = ImageEnhance.Contrast(img).enhance(1.5)

                img = ImageEnhance.Sharpness(img).enhance(1.5)

                img = img.filter(ImageFilter.SHARPEN)

                extracted_text = pytesseract.image_to_string(
                    img,
                    lang="eng",
                    config="--psm 6"
                ).strip()

            scan.extracted_text = extracted_text

            if not extracted_text:

                scan.prediction = "SUSPICIOUS"
                scan.fraud_score = 50.0

                scan.save(
                    update_fields=[
                        "extracted_text",
                        "prediction",
                        "fraud_score"
                    ]
                )

                messages.warning(
                    request,
                    "No readable text was detected. "
                    "Try a clearer screenshot."
                )

            else:

                # Existing ML logic remains unchanged
                prediction_result = predict_job(extracted_text)

                scan.prediction = normalize_ocr_result(
                    prediction_result.get("label")
                )

                scan.fraud_score = float(
                    prediction_result.get(
                        "fraud_score",
                        50
                    )
                )

                scan.save(
                    update_fields=[
                        "extracted_text",
                        "prediction",
                        "fraud_score"
                    ]
                )

                messages.success(
                    request,
                    "Job posting analyzed successfully."
                )

            result = scan

        except Exception as exc:

            scan.extracted_text = scan.extracted_text or ""
            scan.prediction = "SUSPICIOUS"
            scan.fraud_score = 50.0

            scan.save(
                update_fields=[
                    "extracted_text",
                    "prediction",
                    "fraud_score"
                ]
            )

            messages.error(request, str(exc))

            result = scan

    return render(
        request,
        "ocr_scanner/scanner.html",
        {
            "form": form,
            "result": result,
        }
    )


# ---------------------------------------------------------
# RESULT
# ---------------------------------------------------------

@login_required
def ocr_result(request, scan_id):

    scan = OCRScan.objects.filter(
        id=scan_id,
        user=request.user
    ).first()

    if scan is None:
        messages.error(
            request,
            "This OCR record is no longer available."
        )

        return redirect("analysis_history")

    result = normalize_ocr_result(
        scan.prediction
    )

    risk_level = get_risk_level(
        scan.fraud_score
    )

    # Extract details from saved OCR text
    extracted_details = extract_document_details(
        scan.extracted_text or ""
    )

    if result == "GENUINE":

        message = (
            "This job or internship opportunity appears "
            "to be genuine."
        )

        recommendation = (
            "The posting appears relatively safe, but always "
            "verify the company and recruiter before applying."
        )

    elif result == "FAKE":

        message = (
            "This job or internship opportunity appears "
            "to be fraudulent."
        )

        recommendation = (
            "Avoid sharing personal or financial information "
            "and do not pay registration, training, or "
            "security fees."
        )

    else:

        message = (
            "This job or internship opportunity contains "
            "suspicious indicators and requires further "
            "verification."
        )

        recommendation = (
            "Verify the company, recruiter, website and "
            "application details before proceeding."
        )

    return render(
        request,
        "ocr_scanner/result.html",
        {
            "scan": scan,
            "result": result,
            "risk_level": risk_level,
            "message": message,
            "recommendation": recommendation,
            "extracted_details": extracted_details,
        }
    )