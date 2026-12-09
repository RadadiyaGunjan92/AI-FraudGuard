# from django.contrib import messages
# from django.contrib.auth import (
#     authenticate,
#     login,
#     logout,
#     update_session_auth_hash
# )
# from django.contrib.auth.decorators import login_required
# from django.shortcuts import render, redirect, get_object_or_404
# from django.urls import reverse

# from .forms import (
#     RegisterForm,
#     ProfileUpdateForm,
#     CustomPasswordChangeForm
# )

# from detector.models import JobPosting, Prediction
# from url_scanner.models import URLScan
# from ocr_scanner.models import OCRScan


# # =========================================================
# # HELPER FUNCTIONS
# # =========================================================

# def get_risk_level(score):
#     try:
#         score = float(score or 0)
#     except (ValueError, TypeError):
#         score = 0

#     if score < 30:
#         return "LOW"

#     elif score < 70:
#         return "MEDIUM"

#     return "HIGH"


# def normalize_result(result):

#     result = str(result or "").upper().strip()

#     if result in [
#         "GENUINE",
#         "SAFE",
#         "LEGITIMATE",
#         "LEGITIMATE JOB POSTING"
#     ]:
#         return "GENUINE"

#     if result in [
#         "SUSPICIOUS",
#         "REVIEW",
#         "WARNING"
#     ]:
#         return "SUSPICIOUS"

#     if result in [
#         "FAKE",
#         "FRAUD",
#         "FRAUDULENT",
#         "FRAUDULENT JOB POSTING",
#         "DANGEROUS",
#         "HIGH RISK"
#     ]:
#         return "FAKE"

#     return "SUSPICIOUS"

# # =========================================================
# # REGISTER
# # =========================================================

# def register_view(request):

#     if request.user.is_authenticated:
#         return redirect("user_dashboard")

#     form = RegisterForm(
#         request.POST or None
#     )

#     if request.method == "POST" and form.is_valid():

#         form.save()

#         messages.success(
#             request,
#             "Account created successfully. Please login."
#         )

#         return redirect("login")

#     return render(
#         request,
#         "accounts/register.html",
#         {
#             "form": form
#         }
#     )


# # =========================================================
# # LOGIN
# # =========================================================

# def login_view(request):

#     if request.user.is_authenticated:
#         return redirect("user_dashboard")

#     if request.method == "POST":

#         username = request.POST.get(
#             "username",
#             ""
#         ).strip()

#         password = request.POST.get(
#             "password",
#             ""
#         )

#         user = authenticate(
#             request,
#             username=username,
#             password=password
#         )

#         if user:

#             login(
#                 request,
#                 user
#             )

#             messages.success(
#                 request,
#                 f"Welcome back, {user.first_name or user.username}!"
#             )

#             return redirect("user_dashboard")

#         messages.error(
#             request,
#             "Invalid username or password."
#         )

#     return render(
#         request,
#         "accounts/login.html"
#     )


# # =========================================================
# # LOGOUT
# # =========================================================

# @login_required
# def logout_view(request):

#     if request.method != "POST":
#         return redirect("user_dashboard")

#     logout(request)

#     messages.success(
#         request,
#         "You have been logged out successfully."
#     )

#     return redirect("home")


# # =========================================================
# # USER DASHBOARD
# # =========================================================

# @login_required
# def user_dashboard(request):

#     # =========================================================
#     # JOB PREDICTIONS
#     # =========================================================

#     job_qs = (
#         Prediction.objects
#         .filter(
#             job__created_by=request.user
#         )
#         .select_related("job")
#         .order_by("-created_at")
#     )

#     # =========================================================
#     # JOB STATISTICS
#     # =========================================================

#     total = job_qs.count()

#     genuine = job_qs.filter(
#         prediction="GENUINE"
#     ).count()

#     suspicious = job_qs.filter(
#         prediction="SUSPICIOUS"
#     ).count()

#     fake = job_qs.filter(
#         prediction="FAKE"
#     ).count()

#     # =========================================================
#     # AVERAGE FRAUD SCORE
#     # =========================================================

#     scores = []

#     for p in job_qs:

#         try:
#             scores.append(
#                 float(p.fraud_score or 0)
#             )

#         except (ValueError, TypeError):
#             pass

#     if scores:
#         avg = round(
#             sum(scores) / len(scores),
#             2
#         )
#     else:
#         avg = 0

#     # =========================================================
#     # URL SCANS
#     # =========================================================

#     url_qs = (
#         URLScan.objects
#         .filter(
#             user=request.user
#         )
#         .order_by("-created_at")
#     )

#     # =========================================================
#     # OCR SCANS
#     # =========================================================

#     ocr_qs = (
#         OCRScan.objects
#         .filter(
#             user=request.user
#         )
#         .order_by("-created_at")
#     )

#     # =========================================================
#     # COMBINED RECENT ANALYSES
#     #
#     # Job + URL + OCR
#     # બધામાંથી latest records લેશે
#     # પછી date પ્રમાણે sort કરશે
#     # અને અંતે latest 3 overall બતાવશે
#     # =========================================================

#     recent_items = []

#     # =========================================================
#     # JOB
#     # =========================================================

#     for p in job_qs[:3]:

#         score = float(
#             p.fraud_score or 0
#         )

#         company_name = (
#             getattr(
#                 p.job,
#                 "company_name",
#                 ""
#             )
#             or "Company not specified"
#         )

#         recent_items.append({

#             "type": "JOB",

#             # IMPORTANT
#             "id": p.id,

#             "date": p.created_at,

#             "title": (
#                 p.job.title
#                 if p.job and p.job.title
#                 else "Job Opportunity"
#             ),

#             "subtitle": company_name,

#             "result": normalize_result(
#                 p.prediction
#             ),

#             "score": score,

#             "risk": (
#                 p.risk_level
#                 if p.risk_level
#                 else get_risk_level(score)
#             ),
#         })

#     # =========================================================
#     # URL
#     # =========================================================

#     for scan in url_qs[:3]:

#         score = float(
#             scan.risk_score or 0
#         )

#         recent_items.append({

#             "type": "URL",

#             # IMPORTANT
#             # આ line જ NoReverseMatch fix કરે છે
#             "id": scan.id,

#             "date": scan.created_at,

#             "title": (
#                 scan.url
#                 if scan.url
#                 else "URL Scan"
#             ),

#             "subtitle": "URL Security Scan",

#             "result": normalize_result(
#                 scan.result
#             ),

#             "score": score,

#             "risk": get_risk_level(
#                 score
#             ),
#         })

#     # =========================================================
#     # OCR
#     # =========================================================

#     for scan in ocr_qs[:3]:

#         score = float(
#             scan.fraud_score or 0
#         )

#         extracted_text = (
#             scan.extracted_text
#             if scan.extracted_text
#             else "Document Scan"
#         )

#         recent_items.append({

#             "type": "OCR",

#             # IMPORTANT
#             "id": scan.id,

#             "date": scan.created_at,

#             "title": extracted_text[:60],

#             "subtitle": "OCR Document Scan",

#             "result": normalize_result(
#                 scan.prediction
#             ),

#             "score": score,

#             "risk": get_risk_level(
#                 score
#             ),
#         })

#     # =========================================================
#     # SORT ALL TYPES BY DATE
#     # NEWEST FIRST
#     # =========================================================

#     recent_items.sort(
#         key=lambda item: item["date"],
#         reverse=True
#     )

#     # =========================================================
#     # ONLY LATEST 3 OVERALL
#     # =========================================================

#     recent_items = recent_items[:3]

#     # =========================================================
#     # DASHBOARD
#     # =========================================================

#     return render(
#         request,
#         "accounts/dashboard.html",
#         {
#             "total_analyses": total,

#             "genuine_count": genuine,

#             "suspicious_count": suspicious,

#             "fake_count": fake,

#             "average_score": avg,

#             "url_total": url_qs.count(),

#             "ocr_total": ocr_qs.count(),

#             "recent_items": recent_items,
#         }
#     )

# # =========================================================
# # ANALYSIS HISTORY
# # =========================================================

# @login_required
# def analysis_history(request):

#     # =====================================================
#     # JOB
#     # =====================================================

#     predictions = (
#         Prediction.objects
#         .filter(job__created_by=request.user)
#         .select_related("job")
#         .order_by("-created_at")
#     )

#     # =====================================================
#     # OCR
#     # =====================================================

#     ocr_scans = (
#         OCRScan.objects
#         .filter(user=request.user)
#         .order_by("-created_at")
#     )

#     # =====================================================
#     # URL
#     # =====================================================

#     url_scans = (
#         URLScan.objects
#         .filter(user=request.user)
#         .order_by("-created_at")
#     )

#     # =====================================================
#     # GET FILTERS
#     # =====================================================

#     q = request.GET.get("q", "").strip()

#     result_filter = (
#         request.GET.get("result", "")
#         .strip()
#         .upper()
#     )

#     record_type = (
#         request.GET.get("type", "")
#         .strip()
#         .lower()
#     )

#     # =====================================================
#     # SEARCH
#     # =====================================================

#     if q:

#         predictions = predictions.filter(
#             job__title__icontains=q
#         )

#         ocr_scans = ocr_scans.filter(
#             extracted_text__icontains=q
#         )

#         url_scans = url_scans.filter(
#             url__icontains=q
#         )

#     # =====================================================
#     # RESULT FILTER
#     # =====================================================

#     if result_filter:

#         # -------------------------------------------------
#         # GENUINE
#         # -------------------------------------------------

#         if result_filter == "GENUINE":

#             # JOB
#             predictions = predictions.filter(
#                 prediction="GENUINE"
#             )

#             # OCR
#             ocr_scans = ocr_scans.filter(
#                 prediction__in=[
#                     "GENUINE",
#                     "Legitimate Job Posting",
#                     "LEGITIMATE",
#                     "LEGITIMATE JOB POSTING",
#                 ]
#             )

#             # URL
#             url_scans = url_scans.filter(
#                 result__in=[
#                     "SAFE",
#                     "GENUINE",
#                     "LEGITIMATE",
#                 ]
#             )

#         # -------------------------------------------------
#         # SUSPICIOUS
#         # -------------------------------------------------

#         elif result_filter == "SUSPICIOUS":

#             # JOB
#             predictions = predictions.filter(
#                 prediction="SUSPICIOUS"
#             )

#             # OCR
#             ocr_scans = ocr_scans.filter(
#                 prediction__in=[
#                     "SUSPICIOUS",
#                     "REVIEW",
#                     "WARNING",
#                 ]
#             )

#             # URL
#             url_scans = url_scans.filter(
#                 result="SUSPICIOUS"
#             )

#         # -------------------------------------------------
#         # FAKE
#         # -------------------------------------------------

#         elif result_filter == "FAKE":

#             # JOB
#             predictions = predictions.filter(
#                 prediction="FAKE"
#             )

#             # OCR
#             ocr_scans = ocr_scans.filter(
#                 prediction__in=[
#                     "FAKE",
#                     "FRAUD",
#                     "FRAUDULENT",
#                     "Fraudulent Job Posting",
#                     "FRAUDULENT JOB POSTING",
#                 ]
#             )

#             # URL
#             url_scans = url_scans.filter(
#                 result__in=[
#                     "DANGEROUS",
#                     "FAKE",
#                     "FRAUD",
#                     "FRAUDULENT",
#                 ]
#             )

#         # -------------------------------------------------
#         # OCR ONLY
#         # -------------------------------------------------

#         elif result_filter == "OCR":

#             predictions = Prediction.objects.none()

#             url_scans = URLScan.objects.none()

#         # -------------------------------------------------
#         # URL ONLY
#         # -------------------------------------------------

#         elif result_filter == "URL":

#             predictions = Prediction.objects.none()

#             ocr_scans = OCRScan.objects.none()

#     # =====================================================
#     # TYPE FILTER
#     # =====================================================

#     if record_type == "job":

#         ocr_scans = OCRScan.objects.none()

#         url_scans = URLScan.objects.none()

#     elif record_type == "ocr":

#         predictions = Prediction.objects.none()

#         url_scans = URLScan.objects.none()

#     elif record_type == "url":

#         predictions = Prediction.objects.none()

#         ocr_scans = OCRScan.objects.none()

#     # =====================================================
#     # DISPLAY
#     # =====================================================

#     if record_type in [
#         "job",
#         "ocr",
#         "url"
#     ]:

#         # View All
#         predictions_display = predictions
#         ocr_display = ocr_scans
#         url_display = url_scans

#         show_all = True

#     else:

#         # Main History
#         predictions_display = predictions[:3]
#         ocr_display = ocr_scans[:3]
#         url_display = url_scans[:3]

#         show_all = False

#     # =====================================================
#     # RENDER
#     # =====================================================

#     return render(
#         request,
#         "accounts/history.html",
#         {
#             "predictions": predictions_display,
#             "ocr_scans": ocr_display,
#             "url_scans": url_display,

#             "q": q,

#             "result": result_filter,

#             "record_type": record_type,

#             "show_all": show_all,

#             "job_total": predictions.count(),
#             "ocr_total": ocr_scans.count(),
#             "url_total": url_scans.count(),
#         }
#     )


# # =========================================================
# # URL SCAN HISTORY
# # =========================================================

# @login_required
# def url_scan_history(request):

#     qs = (
#         URLScan.objects
#         .filter(
#             user=request.user
#         )
#         .order_by("-created_at")
#     )

#     q = request.GET.get(
#         "q",
#         ""
#     ).strip()

#     if q:

#         qs = qs.filter(
#             url__icontains=q
#         )

#     return render(
#         request,
#         "accounts/url_history.html",
#         {
#             "scans": qs,
#             "q": q
#         }
#     )


# # =========================================================
# # PROFILE
# # =========================================================

# @login_required
# def profile(request):

#     return render(
#         request,
#         "accounts/profile.html",
#         {
#             "profile_form": ProfileUpdateForm(
#                 instance=request.user
#             ),

#             "password_form": CustomPasswordChangeForm(
#                 user=request.user
#             )
#         }
#     )


# # =========================================================
# # EDIT PROFILE
# # =========================================================

# @login_required
# def edit_profile(request):

#     form = ProfileUpdateForm(
#         request.POST or None,
#         instance=request.user
#     )

#     if request.method == "POST" and form.is_valid():

#         form.save()

#         messages.success(
#             request,
#             "Profile updated successfully."
#         )

#         return redirect("profile")

#     return render(
#         request,
#         "accounts/edit_profile.html",
#         {
#             "form": form
#         }
#     )


# # =========================================================
# # CHANGE PASSWORD
# # =========================================================

# @login_required
# def change_password(request):

#     form = CustomPasswordChangeForm(
#         request.user,
#         request.POST or None
#     )

#     if request.method == "POST" and form.is_valid():

#         user = form.save()

#         update_session_auth_hash(
#             request,
#             user
#         )

#         messages.success(
#             request,
#             "Password changed successfully."
#         )

#         return redirect("profile")

#     return render(
#         request,
#         "accounts/change_password.html",
#         {
#             "form": form
#         }
#     )


# # =========================================================
# # CLEAR HISTORY PAGE
# # =========================================================

# @login_required
# def clear_history(request):

#     record_type = request.GET.get(
#         "type",
#         "job"
#     ).strip().lower()

#     if record_type not in [
#         "job",
#         "ocr",
#         "url"
#     ]:
#         record_type = "job"

#     # =====================================================
#     # SELECT RECORDS
#     # =====================================================

#     if record_type == "job":

#         records = (
#             Prediction.objects
#             .filter(
#                 job__created_by=request.user
#             )
#             .select_related("job")
#             .order_by("-created_at")
#         )

#     elif record_type == "ocr":

#         records = (
#             OCRScan.objects
#             .filter(
#                 user=request.user
#             )
#             .order_by("-created_at")
#         )

#     else:

#         records = (
#             URLScan.objects
#             .filter(
#                 user=request.user
#             )
#             .order_by("-created_at")
#         )

#     # =====================================================
#     # CLEAR ALL
#     # =====================================================

#     if request.method == "POST":

#         action = request.POST.get(
#             "action",
#             ""
#         )

#         if action == "clear_all":

#             if record_type == "job":

#                 jobs = list(
#                     JobPosting.objects.filter(created_by=request.user)
#                 )
#                 Prediction.objects.filter(
#                     job__created_by=request.user
#                 ).delete()
#                 JobPosting.objects.filter(
#                     id__in=[job.id for job in jobs]
#                 ).delete()

#                 messages.success(
#                     request,
#                     "All job analysis history has been cleared."
#                 )

#             elif record_type == "ocr":

#                 OCRScan.objects.filter(
#                     user=request.user
#                 ).delete()

#                 messages.success(
#                     request,
#                     "All OCR history has been cleared."
#                 )

#             elif record_type == "url":

#                 URLScan.objects.filter(
#                     user=request.user
#                 ).delete()

#                 messages.success(
#                     request,
#                     "All URL scan history has been cleared."
#                 )

#             return redirect(f"{reverse('analysis_history')}?type={record_type}")

#     # =====================================================
#     # RENDER CLEAR HISTORY PAGE
#     # =====================================================

#     return render(
#         request,
#         "accounts/clear_history.html",
#         {
#             "record_type": record_type,
#             "records": records,
#         }
#     )


# # =========================================================
# # DELETE SINGLE HISTORY RECORD
# # =========================================================

# @login_required
# def delete_history_record(
#     request,
#     record_type,
#     record_id
# ):

#     # Delete should only happen through POST
#     if request.method != "POST":
#         return redirect(
#             f"/accounts/clear-history/?type={record_type}"
#         )

#     record_type = record_type.lower()

#     # =====================================================
#     # JOB
#     # =====================================================

#     if record_type == "job":

#         record = (
#             Prediction.objects
#             .filter(
#                 id=record_id,
#                 job__created_by=request.user
#             )
#             .first()
#         )

#         if record:
#             job = record.job
#             record.delete()
#             # Each job is created for an analysis, so remove its now-unused
#             # JobPosting as well. This prevents orphaned job records.
#             if job and not job.predictions.exists():
#                 job.delete()

#             messages.success(
#                 request,
#                 "Job analysis record deleted successfully."
#             )

#     # =====================================================
#     # OCR
#     # =====================================================

#     elif record_type == "ocr":

#         record = (
#             OCRScan.objects
#             .filter(
#                 id=record_id,
#                 user=request.user
#             )
#             .first()
#         )

#         if record:

#             record.delete()

#             messages.success(
#                 request,
#                 "OCR history record deleted successfully."
#             )

#     # =====================================================
#     # URL
#     # =====================================================

#     elif record_type == "url":

#         record = (
#             URLScan.objects
#             .filter(
#                 id=record_id,
#                 user=request.user
#             )
#             .first()
#         )

#         if record:

#             record.delete()

#             messages.success(
#                 request,
#                 "URL scan history record deleted successfully."
#             )

#     return redirect(f"{reverse('analysis_history')}?type={record_type}")


from django.contrib import messages
from django.http import JsonResponse
from django.contrib.auth import (
    authenticate,
    login,
    logout,
    update_session_auth_hash,
    get_user_model,
)
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import SetPasswordForm
from django.core.mail import EmailMultiAlternatives
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.urls import reverse
from django.conf import settings
from django.utils import timezone
from django.utils.http import urlsafe_base64_encode
from django.utils.encoding import force_bytes
from django.contrib.auth.tokens import default_token_generator

import random
import secrets
import string

from .forms import (
    RegisterForm,
    ProfileUpdateForm,
    CustomPasswordChangeForm,
    ForgotPasswordForm,
)

from detector.models import JobPosting, Prediction
from url_scanner.models import URLScan
from ocr_scanner.models import OCRScan
from django.contrib.auth.models import User

User = get_user_model()


# =========================================================
# PROJECT EMAIL SETTINGS
# =========================================================

PROJECT_NAME = "AI FraudGuard"


def send_project_email(subject, recipient, html_message, text_message=None):
    """
    Sends email using project SMTP configuration.
    """

    if not text_message:
        text_message = (
            "AI FraudGuard\n\n"
            "Please open this email in an HTML-compatible email client."
        )

    from_email = settings.DEFAULT_FROM_EMAIL or settings.EMAIL_HOST_USER or "AI FraudGuard <webmaster@localhost>"
    email = EmailMultiAlternatives(
        subject=subject,
        body=text_message,
        from_email=from_email,
        to=[recipient],
    )

    email.attach_alternative(html_message, "text/html")

    email.send(fail_silently=False)


# =========================================================
# EMAIL HEADER / BRAND
# =========================================================


def project_email_header():

    return """
    <div style="
        background: linear-gradient(135deg, #312e81, #4f46e5, #7c3aed);
        padding: 28px 25px;
        text-align: center;
        border-radius: 14px 14px 0 0;
    ">

        <div style="
            width: 58px;
            height: 58px;
            margin: 0 auto 12px;
            border-radius: 16px;
            background: rgba(255,255,255,0.16);
            color: #ffffff;
            font-size: 28px;
            line-height: 58px;
            font-weight: 800;
        ">
            AI
        </div>

        <h1 style="
            margin: 0;
            color: #ffffff;
            font-family: Arial, sans-serif;
            font-size: 22px;
        ">
            AI FraudGuard
        </h1>

        <p style="
            margin: 7px 0 0;
            color: #e0e7ff;
            font-family: Arial, sans-serif;
            font-size: 13px;
        ">
            Smart Job & Career Safety
        </p>

    </div>
    """


def project_email_wrapper(content):

    return f"""
    <!DOCTYPE html>

    <html>

    <body style="
        margin: 0;
        padding: 25px;
        background: #f5f7fb;
        font-family: Arial, sans-serif;
    ">

        <div style="
            max-width: 600px;
            margin: 0 auto;
            background: #ffffff;
            border: 1px solid #e7eaf2;
            border-radius: 14px;
            box-shadow: 0 10px 30px rgba(15,23,42,.07);
            overflow: hidden;
        ">

            {project_email_header()}

            <div style="
                padding: 30px;
                color: #172033;
                line-height: 1.7;
            ">

                {content}

            </div>

            <div style="
                padding: 18px 30px;
                background: #f8f9ff;
                border-top: 1px solid #e7eaf2;
                text-align: center;
                color: #64748b;
                font-size: 12px;
            ">

                © AI FraudGuard
                <br>
                Career Safety • Fraud Detection • Secure Opportunities

            </div>

        </div>

    </body>

    </html>
    """


# =========================================================
# REGISTRATION EMAIL
# =========================================================


def send_registration_email(user):

    name = user.first_name or user.username

    subject = "Welcome to AI FraudGuard"

    content = f"""
        <h2 style="margin-top:0;color:#172033;">
            Welcome, {name}! 🎉
        </h2>

        <p>
            Your account has been successfully created on
            <strong>AI FraudGuard</strong>.
        </p>

        <div style="
            margin:22px 0;
            padding:18px;
            background:#f5f7ff;
            border:1px solid #e3e6ff;
            border-radius:10px;
        ">

            <strong>Account Registration Successful</strong>

            <p style="margin-bottom:0;color:#64748b;">
                You can now securely login and use our job,
                URL and document fraud detection services.
            </p>

        </div>

        <p>
            For your safety, never share your password or OTP
            with anyone.
        </p>

        <p style="margin-top:25px;">
            Regards,<br>
            <strong>AI FraudGuard</strong>
        </p>
    """

    html_message = project_email_wrapper(content)

    text_message = f"""
Welcome to AI FraudGuard, {name}!

Your account has been successfully created.

You can now login and use AI FraudGuard.

Never share your password or OTP with anyone.

Regards,
AI FraudGuard
"""

    send_project_email(subject, user.email, html_message, text_message)


# =========================================================
# OTP EMAIL
# =========================================================


# =========================================================
# PASSWORD RESET EMAIL
# =========================================================

# =========================================================
# TEMPORARY PASSWORD EMAIL
# =========================================================


def send_password_reset_email(user, temporary_password):

    subject = "Your AI FraudGuard Temporary Password"

    content = f"""
        <h2 style="margin-top:0;color:#172033;">
            Password Reset Successful
        </h2>

        <p>
            Hello <strong>{user.first_name or user.username}</strong>,
        </p>

        <p>
            Your AI FraudGuard password has been reset successfully.
            You can now login using the temporary password below.
        </p>

        <div style="
            margin:25px 0;
            padding:22px;
            background:#f5f7ff;
            border:1px solid #dfe5f2;
            border-radius:14px;
        ">

            <p style="
                margin:0 0 12px;
                color:#64748b;
                font-size:13px;
                font-weight:600;
            ">
                Username
            </p>

            <p style="
                margin:0 0 20px;
                color:#172033;
                font-size:18px;
                font-weight:800;
            ">
                {user.username}
            </p>

            <p style="
                margin:0 0 12px;
                color:#64748b;
                font-size:13px;
                font-weight:600;
            ">
                Temporary Password
            </p>

            <p style="
                margin:0;
                color:#4f46e5;
                font-size:20px;
                font-weight:800;
                letter-spacing:1px;
                word-break:break-all;
            ">
                {temporary_password}
            </p>

        </div>

        <p>
            Use these credentials to login to your AI FraudGuard account.
        </p>

        <p style="
            color:#d97706;
            background:#fff7ed;
            border:1px solid #fed7aa;
            padding:12px 14px;
            border-radius:10px;
            font-size:13px;
        ">
            For your security, please login and change this temporary
            password from your Profile → Change Password section.
        </p>

        <p style="color:#64748b;font-size:13px;">
            If you did not request a password reset, please contact
            the administrator immediately.
        </p>

        <p style="margin-top:25px;">
            Regards,<br>
            <strong>AI FraudGuard</strong>
        </p>
    """

    html_message = project_email_wrapper(content)

    text_message = f"""
AI FraudGuard - Password Reset Successful

Hello {user.first_name or user.username},

Your AI FraudGuard password has been reset.

Username:
{user.username}

Temporary Password:
{temporary_password}

Please login using these credentials and then change your password
from Profile -> Change Password.

If you did not request this password reset, please contact the
administrator immediately.

Regards,
AI FraudGuard
"""

    send_project_email(subject, user.email, html_message, text_message)


# =========================================================
# HELPER FUNCTIONS
# =========================================================


def get_risk_level(score):

    try:
        score = float(score or 0)

    except (ValueError, TypeError):
        score = 0

    if score < 30:
        return "LOW"

    elif score < 70:
        return "MEDIUM"

    return "HIGH"


def normalize_result(result):

    result = str(result or "").upper().strip()

    if result in ["GENUINE", "SAFE", "LEGITIMATE", "LEGITIMATE JOB POSTING"]:
        return "GENUINE"

    if result in ["SUSPICIOUS", "REVIEW", "WARNING"]:
        return "SUSPICIOUS"

    if result in [
        "FAKE",
        "FRAUD",
        "FRAUDULENT",
        "FRAUDULENT JOB POSTING",
        "DANGEROUS",
        "HIGH RISK",
    ]:
        return "FAKE"

    return "SUSPICIOUS"


# =========================================================
# REGISTER
# =========================================================


def register_view(request):

    if request.user.is_authenticated:
        return redirect("user_dashboard")

    form = RegisterForm(request.POST or None)

    if request.method == "POST" and form.is_valid():

        user = form.save()

        # ---------------------------------------------
        # SEND REGISTRATION EMAIL
        # ---------------------------------------------

        try:

            send_registration_email(user)

            messages.success(
                request,
                "Account registered successfully. "
                "A confirmation email has been sent to your email address.",
            )

        except Exception:

            messages.success(
                request, "Account registered successfully. " "Please login."
            )

        return redirect("login")

    return render(request, "accounts/register.html", {"form": form})


# =========================================================
# LOGIN
# =========================================================


# def login_view(request):

#     if request.user.is_authenticated:
#         return redirect("user_dashboard")

#     if request.method == "POST":

#         username = request.POST.get("username", "").strip()

#         password = request.POST.get("password", "")

#         user = authenticate(request, username=username, password=password)

#         if user:

#             # -------------------------------------------------
#             # CHECK EMAIL
#             # -------------------------------------------------

#             if not user.email:

#                 messages.error(
#                     request, "No email address is associated with this account."
#                 )

#                 return render(request, "accounts/login.html")

#             # -------------------------------------------------
#             # GENERATE 6 DIGIT OTP
#             # -------------------------------------------------

#             otp = f"{secrets.randbelow(900000) + 100000:06d}"

#             request.session["login_otp"] = otp

#             request.session["login_user_id"] = user.id

#             request.session["login_otp_time"] = timezone.now().isoformat()

#             request.session["otp_verified"] = False

#             request.session.set_expiry(600)

#             # -------------------------------------------------
#             # SEND OTP EMAIL
#             # -------------------------------------------------

#             try:

#                 send_login_otp_email(user, otp)

#             except Exception:

#                 request.session.flush()

#                 messages.error(
#                     request,
#                     "Unable to send OTP email. " "Please check email configuration.",
#                 )

#                 return render(request, "accounts/login.html")

#             messages.success(
#                 request, "A 6-digit OTP has been sent to your registered email."
#             )

#             return redirect("verify_otp")

#         messages.error(request, "Invalid username or password.")

#     return render(request, "accounts/login.html")





# =========================================================
# LOGIN
# =========================================================

# =========================================================
# LOGIN
# =========================================================

def login_view(request):
    """Authenticate users directly with username and password (no login OTP)."""
    if request.user.is_authenticated:
        return redirect("user_dashboard")

    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")

        if not username or not password:
            messages.error(request, "Please enter both username and password.")
            return render(request, "accounts/login.html", {"entered_username": username})

        user = authenticate(request, username=username, password=password)
        if user is None:
            messages.error(request, "Invalid username or password.")
            return render(request, "accounts/login.html", {"entered_username": username})

        if not user.is_active:
            messages.error(request, "This account is inactive. Please contact the administrator.")
            return render(request, "accounts/login.html", {"entered_username": username})

        login(request, user)
        messages.success(request, f"Welcome back, {user.first_name or user.username}!")
        return redirect("user_dashboard")

    return render(request, "accounts/login.html")


# =========================================================
# VERIFY OTP
# =========================================================


# def verify_otp(request):
#     """
#     Verify the OTP generated during login.
#     OTP is valid for 10 minutes.
#     """

#     # If already logged in, go directly to dashboard
#     if request.user.is_authenticated:
#         return redirect("user_dashboard")

#     # Get login OTP session data
#     user_id = request.session.get("login_user_id")
#     saved_otp = request.session.get("login_otp")
#     otp_time = request.session.get("login_otp_time")

#     # No OTP session
#     if not user_id or not saved_otp or not otp_time:
#         messages.error(request, "OTP session expired. Please login again.")
#         return redirect("login")

#     # IMPORTANT:
#     # Get the user BEFORE rendering the template.
#     user = get_object_or_404(User, id=user_id)

#     # Check OTP expiry
#     try:
#         otp_created = timezone.datetime.fromisoformat(otp_time)

#         if timezone.is_naive(otp_created):
#             otp_created = timezone.make_aware(otp_created)

#         elapsed_seconds = (timezone.now() - otp_created).total_seconds()

#         if elapsed_seconds > 600:
#             request.session.pop("login_otp", None)
#             request.session.pop("login_user_id", None)
#             request.session.pop("login_otp_time", None)

#             messages.error(request, "OTP has expired. Please login again.")

#             return redirect("login")

#     except (ValueError, TypeError):
#         request.session.pop("login_otp", None)
#         request.session.pop("login_user_id", None)
#         request.session.pop("login_otp_time", None)

#         messages.error(request, "Invalid OTP session. Please login again.")

#         return redirect("login")

#     # Handle OTP submission
#     if request.method == "POST":

#         otp = request.POST.get("otp", "").strip()

#         # Correct OTP
#         if otp == str(saved_otp):

#             login(request, user)

#             # Remove temporary OTP session data
#             request.session.pop("login_otp", None)

#             request.session.pop("login_user_id", None)

#             request.session.pop("login_otp_time", None)

#             # Mark OTP as verified
#             request.session["otp_verified"] = True

#             messages.success(
#                 request, f"Welcome back, {user.first_name or user.username}!"
#             )

#             return redirect("user_dashboard")

#         # Wrong OTP
#         messages.error(request, "Invalid OTP. Please enter the correct 6-digit OTP.")

#     # GET request OR invalid OTP POST
#     return render(request, "accounts/verify_otp.html", {"email": user.email})



# =========================================================
# FORGOT PASSWORD
# =========================================================


def forgot_password(request):

    if request.user.is_authenticated:
        return redirect("user_dashboard")

    form = ForgotPasswordForm(request.POST or None)

    if request.method == "POST" and form.is_valid():

        email = form.cleaned_data["email"]

        user = User.objects.filter(email__iexact=email).first()

        if user:

            # -------------------------------------------------
            # GENERATE SECURE TEMPORARY PASSWORD
            # -------------------------------------------------

            characters = string.ascii_letters + string.digits

            temporary_password = "".join(secrets.choice(characters) for _ in range(12))

            # -------------------------------------------------
            # SAVE TEMPORARY PASSWORD
            # -------------------------------------------------

            user.set_password(temporary_password)

            user.save(update_fields=["password"])

            # -------------------------------------------------
            # SEND USERNAME + TEMPORARY PASSWORD
            # -------------------------------------------------

            try:

                send_password_reset_email(user, temporary_password)

            except Exception:

                messages.error(
                    request, "Unable to send reset email. Please try again later."
                )

                return render(request, "accounts/forgot_password.html", {"form": form})

        messages.success(
            request,
            "If an account with this email exists, "
            "your username and temporary password have been sent "
            "to your registered email.",
        )

        return redirect("login")

    return render(request, "accounts/forgot_password.html", {"form": form})


# =========================================================
# PASSWORD RESET CONFIRM
# =========================================================


# def password_reset_confirm(request, uidb64, token):

#     try:

#         from django.utils.encoding import force_str

#         uid = force_str(uidb64)

#         user = User.objects.get(pk=uid)

#     except (TypeError, ValueError, OverflowError, User.DoesNotExist):

#         user = None

#     if user is None:

#         messages.error(request, "This password reset link is invalid.")

#         return redirect("forgot_password")

#     if not default_token_generator.check_token(user, token):

#         messages.error(request, "This password reset link has expired or is invalid.")

#         return redirect("forgot_password")

#     form = SetPasswordForm(user, request.POST or None)

#     if request.method == "POST" and form.is_valid():

#         form.save()

#         messages.success(
#             request,
#             "Your password has been changed successfully. "
#             "Please login with your new password.",
#         )

#         return redirect("login")

#     return render(request, "accounts/password_reset_confirm.html", {"form": form})


# =========================================================
# LOGOUT
# =========================================================


@login_required
def logout_view(request):

    if request.method != "POST":

        return redirect("user_dashboard")

    logout(request)

    messages.success(request, "You have been logged out successfully.")

    return redirect("home")


# =========================================================
# USER DASHBOARD
# =========================================================


@login_required
def user_dashboard(request):

    job_qs = (
        Prediction.objects.filter(job__created_by=request.user)
        .select_related("job")
        .order_by("-created_at")
    )

    total = job_qs.count()

    genuine = job_qs.filter(prediction="GENUINE").count()

    suspicious = job_qs.filter(prediction="SUSPICIOUS").count()

    fake = job_qs.filter(prediction="FAKE").count()

    scores = []

    for p in job_qs:

        try:

            scores.append(float(p.fraud_score or 0))

        except (ValueError, TypeError):

            pass

    if scores:

        avg = round(sum(scores) / len(scores), 2)

    else:

        avg = 0

    url_qs = URLScan.objects.filter(user=request.user).order_by("-created_at")

    ocr_qs = OCRScan.objects.filter(user=request.user).order_by("-created_at")

    recent_items = []

    # =====================================================
    # JOB
    # =====================================================

    for p in job_qs[:3]:

        score = float(p.fraud_score or 0)

        company_name = getattr(p.job, "company_name", "") or "Company not specified"

        recent_items.append(
            {
                "type": "JOB",
                "id": p.id,
                "date": p.created_at,
                "title": (p.job.title if p.job and p.job.title else "Job Opportunity"),
                "subtitle": company_name,
                "result": normalize_result(p.prediction),
                "score": score,
                "risk": (p.risk_level if p.risk_level else get_risk_level(score)),
            }
        )

    # =====================================================
    # URL
    # =====================================================

    for scan in url_qs[:3]:

        score = float(scan.risk_score or 0)

        recent_items.append(
            {
                "type": "URL",
                "id": scan.id,
                "date": scan.created_at,
                "title": (scan.url if scan.url else "URL Scan"),
                "subtitle": "URL Security Scan",
                "result": normalize_result(scan.result),
                "score": score,
                "risk": get_risk_level(score),
            }
        )

    # =====================================================
    # OCR
    # =====================================================

    for scan in ocr_qs[:3]:

        score = float(scan.fraud_score or 0)

        extracted_text = scan.extracted_text if scan.extracted_text else "Document Scan"

        recent_items.append(
            {
                "type": "OCR",
                "id": scan.id,
                "date": scan.created_at,
                "title": extracted_text[:60],
                "subtitle": "OCR Document Scan",
                "result": normalize_result(scan.prediction),
                "score": score,
                "risk": get_risk_level(score),
            }
        )

    recent_items.sort(key=lambda item: item["date"], reverse=True)

    recent_items = recent_items[:3]

    return render(
        request,
        "accounts/dashboard.html",
        {
            "total_analyses": total,
            "genuine_count": genuine,
            "suspicious_count": suspicious,
            "fake_count": fake,
            "average_score": avg,
            "url_total": url_qs.count(),
            "ocr_total": ocr_qs.count(),
            "recent_items": recent_items,
        },
    )


# =========================================================
# ANALYSIS HISTORY
# =========================================================


@login_required
def analysis_history(request):

    predictions = (
        Prediction.objects.filter(job__created_by=request.user)
        .select_related("job")
        .order_by("-created_at")
    )

    ocr_scans = OCRScan.objects.filter(user=request.user).order_by("-created_at")

    url_scans = URLScan.objects.filter(user=request.user).order_by("-created_at")

    q = request.GET.get("q", "").strip()

    result_filter = request.GET.get("result", "").strip().upper()

    record_type = request.GET.get("type", "").strip().lower()

    if q:

        predictions = predictions.filter(job__title__icontains=q)

        ocr_scans = ocr_scans.filter(extracted_text__icontains=q)

        url_scans = url_scans.filter(url__icontains=q)

    if result_filter:

        if result_filter == "GENUINE":

            predictions = predictions.filter(prediction="GENUINE")

            ocr_scans = ocr_scans.filter(
                prediction__in=[
                    "GENUINE",
                    "Legitimate Job Posting",
                    "LEGITIMATE",
                    "LEGITIMATE JOB POSTING",
                ]
            )

            url_scans = url_scans.filter(
                result__in=[
                    "SAFE",
                    "GENUINE",
                    "LEGITIMATE",
                ]
            )

        elif result_filter == "SUSPICIOUS":

            predictions = predictions.filter(prediction="SUSPICIOUS")

            ocr_scans = ocr_scans.filter(
                prediction__in=[
                    "SUSPICIOUS",
                    "REVIEW",
                    "WARNING",
                ]
            )

            url_scans = url_scans.filter(result="SUSPICIOUS")

        elif result_filter == "FAKE":

            predictions = predictions.filter(prediction="FAKE")

            ocr_scans = ocr_scans.filter(
                prediction__in=[
                    "FAKE",
                    "FRAUD",
                    "FRAUDULENT",
                    "Fraudulent Job Posting",
                    "FRAUDULENT JOB POSTING",
                ]
            )

            url_scans = url_scans.filter(
                result__in=[
                    "DANGEROUS",
                    "FAKE",
                    "FRAUD",
                    "FRAUDULENT",
                ]
            )

        elif result_filter == "OCR":

            predictions = Prediction.objects.none()

            url_scans = URLScan.objects.none()

        elif result_filter == "URL":

            predictions = Prediction.objects.none()

            ocr_scans = OCRScan.objects.none()

    if record_type == "job":

        ocr_scans = OCRScan.objects.none()

        url_scans = URLScan.objects.none()

    elif record_type == "ocr":

        predictions = Prediction.objects.none()

        url_scans = URLScan.objects.none()

    elif record_type == "url":

        predictions = Prediction.objects.none()

        ocr_scans = OCRScan.objects.none()

    if record_type in ["job", "ocr", "url"]:

        predictions_display = predictions

        ocr_display = ocr_scans

        url_display = url_scans

        show_all = True

    else:

        predictions_display = predictions[:3]

        ocr_display = ocr_scans[:3]

        url_display = url_scans[:3]

        show_all = False

    return render(
        request,
        "accounts/history.html",
        {
            "predictions": predictions_display,
            "ocr_scans": ocr_display,
            "url_scans": url_display,
            "q": q,
            "result": result_filter,
            "record_type": record_type,
            "show_all": show_all,
            "job_total": predictions.count(),
            "ocr_total": ocr_scans.count(),
            "url_total": url_scans.count(),
        },
    )


# =========================================================
# URL SCAN HISTORY
# =========================================================


@login_required
def url_scan_history(request):

    qs = URLScan.objects.filter(user=request.user).order_by("-created_at")

    q = request.GET.get("q", "").strip()

    if q:

        qs = qs.filter(url__icontains=q)

    return render(request, "accounts/url_history.html", {"scans": qs, "q": q})


# =========================================================
# PROFILE
# =========================================================


@login_required
def profile(request):

    return render(
        request,
        "accounts/profile.html",
        {
            "profile_form": ProfileUpdateForm(instance=request.user),
            "password_form": CustomPasswordChangeForm(user=request.user),
        },
    )


# =========================================================
# EDIT PROFILE
# =========================================================


@login_required
def edit_profile(request):

    form = ProfileUpdateForm(request.POST or None, instance=request.user)

    if request.method == "POST" and form.is_valid():

        form.save()

        messages.success(request, "Profile updated successfully.")

        return redirect("profile")

    return render(request, "accounts/edit_profile.html", {"form": form})


# =========================================================
# CHANGE PASSWORD
# =========================================================

@login_required
def change_password(request):

    form = CustomPasswordChangeForm(
        request.user,
        request.POST or None
    )

    if request.method == "POST":

        if form.is_valid():

            user = form.save()

            update_session_auth_hash(
                request,
                user
            )

            messages.success(
                request,
                "Password changed successfully. Your new password is now active."
            )

            return redirect("profile")

    return render(
        request,
        "accounts/change_password.html",
        {
            "form": form
        }
    )

# =========================================================
# CLEAR HISTORY PAGE
# =========================================================


@login_required
def clear_history(request):

    record_type = request.GET.get("type", "job").strip().lower()

    if record_type not in ["job", "ocr", "url"]:

        record_type = "job"

    if record_type == "job":

        records = (
            Prediction.objects.filter(job__created_by=request.user)
            .select_related("job")
            .order_by("-created_at")
        )

    elif record_type == "ocr":

        records = OCRScan.objects.filter(user=request.user).order_by("-created_at")

    else:

        records = URLScan.objects.filter(user=request.user).order_by("-created_at")

    if request.method == "POST":

        action = request.POST.get("action", "")

        if action == "clear_all":

            if record_type == "job":

                jobs = list(JobPosting.objects.filter(created_by=request.user))

                Prediction.objects.filter(job__created_by=request.user).delete()

                JobPosting.objects.filter(id__in=[job.id for job in jobs]).delete()

                messages.success(request, "All job analysis history has been cleared.")

            elif record_type == "ocr":

                OCRScan.objects.filter(user=request.user).delete()

                messages.success(request, "All OCR history has been cleared.")

            elif record_type == "url":

                URLScan.objects.filter(user=request.user).delete()

                messages.success(request, "All URL scan history has been cleared.")

            return redirect(f"{reverse('analysis_history')}?type={record_type}")

    return render(
        request,
        "accounts/clear_history.html",
        {
            "record_type": record_type,
            "records": records,
        },
    )


# =========================================================
# DELETE SINGLE HISTORY RECORD
# =========================================================


@login_required
def delete_history_record(request, record_type, record_id):

    if request.method != "POST":

        return redirect(f"/accounts/clear-history/?type={record_type}")

    record_type = record_type.lower()

    # =====================================================
    # JOB
    # =====================================================

    if record_type == "job":

        record = Prediction.objects.filter(
            id=record_id, job__created_by=request.user
        ).first()

        if record:

            job = record.job

            record.delete()

            if job and not job.predictions.exists():

                job.delete()

            messages.success(request, "Job analysis record deleted successfully.")

    # =====================================================
    # OCR
    # =====================================================

    elif record_type == "ocr":

        record = OCRScan.objects.filter(id=record_id, user=request.user).first()

        if record:

            record.delete()

            messages.success(request, "OCR history record deleted successfully.")

    # =====================================================
    # URL
    # =====================================================

    elif record_type == "url":

        record = URLScan.objects.filter(id=record_id, user=request.user).first()

        if record:

            record.delete()

            messages.success(request, "URL scan history record deleted successfully.")

    return redirect(f"{reverse('analysis_history')}?type={record_type}")
