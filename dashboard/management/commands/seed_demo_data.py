from io import BytesIO

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.db import transaction
from PIL import Image, ImageDraw, ImageFont

from detector.models import FraudFlag, JobPosting, Prediction
from ocr_scanner.models import OCRScan
from url_scanner.models import URLScan


class Command(BaseCommand):
    help = "Replace old prediction/URL/OCR records with 3 controlled demo records each without deleting users."

    def make_image(self, title, lines):
        image = Image.new("RGB", (1200, 800), "white")
        draw = ImageDraw.Draw(image)
        try:
            font = ImageFont.truetype("arial.ttf", 34)
            small = ImageFont.truetype("arial.ttf", 26)
        except OSError:
            font = ImageFont.load_default()
            small = ImageFont.load_default()
        draw.text((55, 45), title, fill="#10233f", font=font)
        y = 125
        for line in lines:
            draw.text((55, y), line, fill="#26384f", font=small)
            y += 52
        buf = BytesIO()
        image.save(buf, format="PNG")
        return buf.getvalue()

    @transaction.atomic
    def handle(self, *args, **options):
        User = get_user_model()
        user = User.objects.filter(username="demo_user").first()
        if user is None:
            user = User.objects.filter(is_staff=False, is_active=True).order_by("id").first()
        if user is None:
            user = User.objects.create_user(
                username="demo_user",
                password="DemoUser@123",
                email="demo_user@example.com",
            )
            self.stdout.write(self.style.WARNING("Created missing demo_user."))

        # Remove old records and their OCR media, but never remove users.
        for scan in OCRScan.objects.all():
            if scan.image:
                try:
                    scan.image.delete(save=False)
                except Exception:
                    pass
        OCRScan.objects.all().delete()
        URLScan.objects.all().delete()
        JobPosting.objects.all().delete()  # cascades Prediction + FraudFlag

        # ---------------- JOB / PREDICTION ----------------
        jobs = [
            {
                "title": "Software Engineer Intern",
                "company_name": "Infosys",
                "job_type": "INTERNSHIP",
                "description": "Structured internship opportunity with a detailed role description, team information, development work and a standard application process.",
                "requirements": "B.Tech/B.E. in Computer Science, programming fundamentals and communication skills.",
                "salary": "₹20,000–30,000/month",
                "location": "Bengaluru",
                "experience": "0–1 years",
                "education": "B.Tech/B.E. CS",
                "contact_email": "careers@example.com",
                "contact_phone": "+91 98765 43210",
                "application_url": "https://example.com/careers/software-engineer-intern",
                "prediction": "GENUINE", "score": 4.22, "confidence": 95.78, "risk": "LOW",
                "explanation": "Controlled demo record representing a genuine-looking opportunity with structured requirements, compensation and application details.",
                "flags": [("GREEN", "Detailed opportunity information is provided.", "LOW"), ("GREEN", "HTTPS application link is provided.", "LOW")],
            },
            {
                "title": "Remote Career Registration Program",
                "company_name": "Career Connect Services",
                "job_type": "JOB",
                "description": "Work-from-home opportunity with limited vacancies. Candidates are asked to verify onboarding details and complete a quick registration step before joining.",
                "requirements": "Basic communication skills; prior experience preferred.",
                "salary": "₹25,000/month",
                "location": "Remote",
                "experience": "0–2 years",
                "education": "Any graduate",
                "contact_email": "careers@outlook.com",
                "contact_phone": "+91 98765 12345",
                "application_url": "http://example.com/apply",
                "prediction": "SUSPICIOUS", "score": 55.0, "confidence": 55.0, "risk": "MEDIUM",
                "explanation": "Controlled demo record containing mixed legitimate and suspicious indicators that require verification before proceeding.",
                "flags": [("RED", "Application contact uses a free email provider.", "MEDIUM"), ("RED", "Application link does not use HTTPS.", "MEDIUM"), ("GREEN", "Requirements information is provided.", "LOW")],
            },
            {
                "title": "URGENT Online Data Entry Job – Earn ₹50,000 Weekly",
                "company_name": "Global Online Career Solutions",
                "job_type": "JOB",
                "description": "URGENT hiring with limited vacancies and guaranteed weekly income. Pay a ₹2,999 registration fee and send bank details immediately to confirm your job.",
                "requirements": "No experience required. No qualification required.",
                "salary": "₹50,000–80,000/week",
                "location": "Work From Home",
                "experience": "No experience",
                "education": "No qualification",
                "contact_email": "globalcareers@gmail.com",
                "contact_phone": "+91 90000 11111",
                "application_url": "http://example.com/urgent-data-entry",
                "prediction": "FAKE", "score": 96.0, "confidence": 96.0, "risk": "HIGH",
                "explanation": "Controlled demo record representing a high-risk posting with fee requests, urgency, guaranteed income language and a free email contact.",
                "flags": [("RED", "Registration or processing fee is requested.", "HIGH"), ("RED", "Urgent hiring language is used.", "HIGH"), ("RED", "Application contact uses a free email provider.", "MEDIUM")],
            },
        ]
        for item in jobs:
            job = JobPosting.objects.create(created_by=user, **{k: item[k] for k in [
                "title", "company_name", "job_type", "description", "requirements", "salary", "location", "experience", "education", "contact_email", "contact_phone", "application_url"
            ]})
            prediction = Prediction.objects.create(job=job, prediction=item["prediction"], fraud_score=item["score"], confidence=item["confidence"], risk_level=item["risk"], explanation=item["explanation"])
            FraudFlag.objects.bulk_create([
                FraudFlag(prediction=prediction, flag_type=t, message=m, severity=s) for t, m, s in item["flags"]
            ])

        # ---------------- URL SCANS ----------------
        urls = [
            ("https://www.google.com", True, "www.google.com", False, 4.0, "GENUINE", "[GREEN] HTTPS is enabled | [GREEN] Well-formed public domain"),
            ("http://example.com/login/account", False, "example.com", False, 52.0, "SUSPICIOUS", "[RED] HTTP connection | [RED] Login path requires additional verification"),
            ("http://198.51.100.20/urgent-payment", False, "198.51.100.20", True, 96.0, "FAKE", "[RED] IP address used instead of a normal domain | [RED] Suspicious payment path | [RED] HTTP connection"),
        ]
        for url, https, domain, suspicious, score, result, details in urls:
            URLScan.objects.create(user=user, url=url, is_https=https, domain=domain, domain_suspicious=suspicious, risk_score=score, result=result, details=details)

        # ---------------- OCR SCANS ----------------
        ocr_items = [
            ("ocr_genuine_demo.png", "Software Engineer Internship\nCompany: Infosys\nStipend: ₹25,000/month\nApply: https://example.com/careers", "GENUINE", 5.0),
            ("ocr_suspicious_demo.png", "Remote Job\nSalary: ₹40,000/month\nRegistration required\nContact: jobs@outlook.com", "SUSPICIOUS", 55.0),
            ("ocr_fake_demo.png", "URGENT JOB\nEarn ₹50,000 weekly\nPay ₹2,999 registration fee\nSend bank details now", "FAKE", 96.0),
        ]
        for filename, text, prediction, score in ocr_items:
            content = self.make_image("AI FraudGuard OCR Demo", text.splitlines())
            scan = OCRScan.objects.create(user=user, extracted_text=text, prediction=prediction, fraud_score=score)
            scan.image.save(filename, ContentFile(content), save=True)

        self.stdout.write(self.style.SUCCESS("Demo data refreshed successfully."))
        self.stdout.write("Users preserved: %s" % User.objects.count())
        self.stdout.write("Job predictions: %s (1 GENUINE / 1 SUSPICIOUS / 1 FAKE)" % Prediction.objects.count())
        self.stdout.write("URL scans: %s (1 GENUINE / 1 SUSPICIOUS / 1 FAKE)" % URLScan.objects.count())
        self.stdout.write("OCR scans: %s (1 GENUINE / 1 SUSPICIOUS / 1 FAKE)" % OCRScan.objects.count())
