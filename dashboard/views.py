from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Avg, Q
from django.db.models.deletion import ProtectedError
from django.shortcuts import get_object_or_404, redirect, render

from detector.models import JobPosting, Prediction, ModelMetric
from url_scanner.models import URLScan
from ocr_scanner.models import OCRScan
from reports.models import Report

from .forms import AdminUserCreateForm, AdminUserUpdateForm


User = get_user_model()


# ============================================================
# ADMIN DASHBOARD
# ============================================================

@staff_member_required
def admin_dashboard(request):

    predictions = Prediction.objects.all()
    url_scans = URLScan.objects.all()
    ocr_scans = OCRScan.objects.all()

    recent_activity = []

    # --------------------------------------------------------
    # JOB PREDICTIONS
    # --------------------------------------------------------

    for prediction in predictions.select_related(
        "job",
        "job__created_by"
    ).order_by("-created_at")[:5]:

        recent_activity.append({
            "type": "JOB",
            "date": prediction.created_at,
            "title": (
                prediction.job.title
                if prediction.job
                else "Job Prediction"
            ),
            "subtitle": (
                prediction.job.created_by.username
                if prediction.job and prediction.job.created_by
                else "—"
            ),
            "result": prediction.prediction,
            "score": prediction.fraud_score,
        })

    # --------------------------------------------------------
    # OCR SCANS
    # --------------------------------------------------------

    for scan in ocr_scans.select_related(
        "user"
    ).order_by("-created_at")[:5]:

        recent_activity.append({
            "type": "OCR",
            "date": scan.created_at,
            "title": (
                (scan.extracted_text or "Document Scan")[:60]
            ),
            "subtitle": (
                scan.user.username
                if scan.user
                else "—"
            ),
            "result": scan.prediction or "UNKNOWN",
            "score": scan.fraud_score,
        })

    # --------------------------------------------------------
    # URL SCANS
    # --------------------------------------------------------

    for scan in url_scans.select_related(
        "user"
    ).order_by("-created_at")[:5]:

        recent_activity.append({
            "type": "URL",
            "date": scan.created_at,
            "title": scan.url,
            "subtitle": (
                scan.user.username
                if scan.user
                else "—"
            ),
            "result": scan.result,
            "score": scan.risk_score,
        })

    # Latest activity first
    recent_activity.sort(
        key=lambda item: item["date"],
        reverse=True
    )

    # --------------------------------------------------------
    # USERS
    # --------------------------------------------------------

    recent_users = User.objects.order_by(
        "-date_joined"
    )[:5]

    # --------------------------------------------------------
    # LATEST MODEL
    # --------------------------------------------------------

    latest_model = ModelMetric.objects.order_by(
        "-trained_at"
    ).first()

    # --------------------------------------------------------
    # JOB COUNTS
    # --------------------------------------------------------

    job_count = JobPosting.objects.filter(
        job_type="JOB"
    ).count()

    internship_count = JobPosting.objects.filter(
        job_type="INTERNSHIP"
    ).count()

    # --------------------------------------------------------
    # USER ROLE COUNTS
    # --------------------------------------------------------

    superuser_count = User.objects.filter(
        is_superuser=True
    ).count()

    staff_count = User.objects.filter(
        is_staff=True
    ).count()

    inactive_users = User.objects.filter(
        is_active=False
    ).count()

    # --------------------------------------------------------
    # DASHBOARD CONTEXT
    # --------------------------------------------------------

    context = {

        # Users
        "total_users": User.objects.count(),

        "active_users": User.objects.filter(
            is_active=True
        ).count(),

        "inactive_users": inactive_users,

        "superuser_count": superuser_count,

        "staff_count": staff_count,

        # Jobs
        "total_jobs": JobPosting.objects.count(),

        "job_count": job_count,

        "internship_count": internship_count,

        # Predictions
        "total_predictions": predictions.count(),

        "genuine_count": predictions.filter(
            prediction="GENUINE"
        ).count(),

        "suspicious_count": predictions.filter(
            prediction="SUSPICIOUS"
        ).count(),

        "fake_count": predictions.filter(
            prediction="FAKE"
        ).count(),

        # URL scans
        "total_url_scans": url_scans.count(),

        "safe_url_count": url_scans.filter(
            result__in=[
                "SAFE",
                "GENUINE",
                "LEGITIMATE"
            ]
        ).count(),

        "dangerous_url_count": url_scans.filter(
            result__in=[
                "DANGEROUS",
                "FAKE",
                "FRAUD",
                "FRAUDULENT"
            ]
        ).count(),

        # OCR
        "total_ocr_scans": ocr_scans.count(),

        # Reports
        "total_reports": Report.objects.count(),

        "pdf_reports": Report.objects.filter(
            report_type="PDF"
        ).count(),

        "csv_reports": Report.objects.filter(
            report_type="CSV"
        ).count(),

        # Average fraud score
        "average_fraud_score": round(
            predictions.aggregate(
                average=Avg("fraud_score")
            )["average"] or 0,
            2
        ),

        # Activity
        "recent_activity": recent_activity[:8],

        # Users
        "recent_users": recent_users,

        # Model
        "latest_model": latest_model,
    }

    return render(
        request,
        "dashboard/admin_dashboard.html",
        context
    )


# ============================================================
# ADMIN USER MANAGEMENT
# ============================================================

@staff_member_required
def admin_users(request):

    search_query = request.GET.get(
        "q",
        ""
    ).strip()

    users = User.objects.all().order_by(
        "-date_joined"
    )

    # Search users
    if search_query:

        users = users.filter(
            Q(username__icontains=search_query)
            | Q(first_name__icontains=search_query)
            | Q(last_name__icontains=search_query)
            | Q(email__icontains=search_query)
        )

    context = {
        "users": users,
        "search_query": search_query,
    }

    return render(
        request,
        "dashboard/admin_users.html",
        context
    )


# ============================================================
# ADD NEW USER
# ============================================================

@staff_member_required
def admin_user_create(request):

    can_manage_admins = request.user.is_superuser

    if request.method == "POST":

        form = AdminUserCreateForm(
            request.POST,
            can_manage_admins=can_manage_admins
        )

        if form.is_valid():

            user = form.save()

            messages.success(
                request,
                f"User '{user.username}' created successfully."
            )

            return redirect("admin_users")

    else:

        form = AdminUserCreateForm(
            can_manage_admins=can_manage_admins
        )

    return render(
        request,
        "dashboard/admin_user_form.html",
        {
            "form": form,
            "page_title": "Add User",
            "submit_text": "Create User",
            "is_create": True,
        }
    )


# ============================================================
# UPDATE USER
# ============================================================

@staff_member_required
def admin_user_edit(request, user_id):

    user = get_object_or_404(
        User,
        id=user_id
    )

    # Normal staff cannot manage admin accounts.
    if (
        not request.user.is_superuser
        and (
            user.is_staff
            or user.is_superuser
        )
    ):

        messages.error(
            request,
            "You do not have permission to manage administrator accounts."
        )

        return redirect("admin_users")

    can_manage_admins = request.user.is_superuser

    if request.method == "POST":

        form = AdminUserUpdateForm(
            request.POST,
            instance=user,
            can_manage_admins=can_manage_admins
        )

        if form.is_valid():

            # Prevent current admin from disabling themselves.
            if user == request.user:

                if not form.cleaned_data.get(
                    "is_active",
                    True
                ):

                    form.add_error(
                        "is_active",
                        "You cannot deactivate your own account."
                    )

                # Prevent current superuser from removing
                # their own superuser access.
                if (
                    request.user.is_superuser
                    and "is_superuser" in form.cleaned_data
                    and not form.cleaned_data.get(
                        "is_superuser"
                    )
                ):

                    form.add_error(
                        "is_superuser",
                        "You cannot remove your own superuser access."
                    )

            if not form.errors:

                updated_user = form.save()

                messages.success(
                    request,
                    f"User '{updated_user.username}' updated successfully."
                )

                return redirect("admin_users")

    else:

        form = AdminUserUpdateForm(
            instance=user,
            can_manage_admins=can_manage_admins
        )

    return render(
        request,
        "dashboard/admin_user_form.html",
        {
            "form": form,
            "page_title": "Edit User",
            "submit_text": "Save Changes",
            "is_create": False,
            "managed_user": user,
        }
    )


# ============================================================
# DELETE USER
# ============================================================

@staff_member_required
def admin_user_delete(request, user_id):

    if request.method != "POST":

        return redirect("admin_users")

    user = get_object_or_404(
        User,
        id=user_id
    )

    # Prevent deleting yourself.
    if user == request.user:

        messages.error(
            request,
            "You cannot delete your own account."
        )

        return redirect("admin_users")

    # Normal staff cannot delete admins.
    if (
        not request.user.is_superuser
        and (
            user.is_staff
            or user.is_superuser
        )
    ):

        messages.error(
            request,
            "Only a superuser can delete administrator accounts."
        )

        return redirect("admin_users")

    # Prevent deleting the last superuser.
    if user.is_superuser:

        superuser_count = User.objects.filter(
            is_superuser=True
        ).count()

        if superuser_count <= 1:

            messages.error(
                request,
                "The last superuser cannot be deleted."
            )

            return redirect("admin_users")

    username = user.username

    try:

        user.delete()

        messages.success(
            request,
            f"User '{username}' deleted successfully."
        )

    except ProtectedError:

        messages.error(
            request,
            (
                f"User '{username}' cannot be deleted because "
                "other records depend on this account."
            )
        )

    return redirect("admin_users")


# ============================================================
# ADMIN PREDICTIONS
# ============================================================

@staff_member_required
def admin_predictions(request):

    predictions = Prediction.objects.select_related(
        "job",
        "job__created_by"
    ).order_by(
        "-created_at"
    )

    return render(
        request,
        "dashboard/admin_predictions.html",
        {
            "predictions": predictions
        }
    )


# ============================================================
# ADMIN URL SCANS
# ============================================================

@staff_member_required
def admin_url_scans(request):

    scans = URLScan.objects.select_related(
        "user"
    ).order_by(
        "-created_at"
    )

    return render(
        request,
        "dashboard/admin_url_scans.html",
        {
            "scans": scans
        }
    )


# ============================================================
# DELETE PREDICTION
# ============================================================

@staff_member_required
def delete_prediction(request, prediction_id):

    if request.method == "POST":

        record = Prediction.objects.filter(
            id=prediction_id
        ).first()

        if record:

            record.delete()

            messages.success(
                request,
                "Prediction deleted successfully."
            )

        else:

            messages.warning(
                request,
                "Prediction record was already removed."
            )

    return redirect("admin_predictions")


# ============================================================
# DELETE URL SCAN
# ============================================================

@staff_member_required
def delete_url_scan(request, scan_id):

    if request.method == "POST":

        record = URLScan.objects.filter(
            id=scan_id
        ).first()

        if record:

            record.delete()

            messages.success(
                request,
                "URL scan deleted successfully."
            )

        else:

            messages.warning(
                request,
                "URL scan record was already removed."
            )

    return redirect("admin_url_scans")