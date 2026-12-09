import csv
import io

from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.files.base import ContentFile
from django.http import HttpResponse, FileResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.db.models import Avg

from detector.models import Prediction
from url_scanner.models import URLScan
from ocr_scanner.models import OCRScan
from .models import Report


@login_required
def reports_dashboard(request):
    qs = Prediction.objects.filter(job__created_by=request.user)
    average = qs.aggregate(a=Avg("fraud_score"))["a"] or 0
    context = {
        "total_predictions": qs.count(),
        "genuine_count": qs.filter(prediction="GENUINE").count(),
        "suspicious_count": qs.filter(prediction="SUSPICIOUS").count(),
        "fake_count": qs.filter(prediction="FAKE").count(),
        "low_risk": qs.filter(risk_level="LOW").count(),
        "medium_risk": qs.filter(risk_level="MEDIUM").count(),
        "high_risk": qs.filter(risk_level="HIGH").count(),
        "average_score": round(average, 2),
        "total_url_scans": URLScan.objects.filter(user=request.user).count(),
    }
    return render(request, "reports/reports.html", context)


@login_required
def prediction_history(request):
    predictions = (
        Prediction.objects
        .filter(job__created_by=request.user)
        .select_related("job")
        .order_by("-created_at")[:3]
    )
    ocr_scans = (
        OCRScan.objects
        .filter(user=request.user)
        .order_by("-created_at")[:3]
    )
    url_scans = (
        URLScan.objects
        .filter(user=request.user)
        .order_by("-created_at")[:3]
    )
    return render(request, "reports/prediction_history.html", {
        "predictions": predictions,
        "ocr_scans": ocr_scans,
        "url_scans": url_scans,
    })


def _save_report(user, report_type, filename, content):
    report = Report(
        user=user,
        report_type=report_type,
        file_name=filename,
    )
    report.file.save(filename, ContentFile(content), save=True)
    return report


def _filtered_reports(request, report_type):
    reports = (
        Report.objects
        .filter(user=request.user, report_type=report_type)
        .order_by("-created_at")
    )

    from_date = request.GET.get("from_date", "").strip()
    to_date = request.GET.get("to_date", "").strip()

    if from_date:
        reports = reports.filter(created_at__date__gte=from_date)

    if to_date:
        reports = reports.filter(created_at__date__lte=to_date)

    return reports, from_date, to_date


@login_required
def export_predictions_csv(request):
    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer)
    writer.writerow([
        "Date", "Title", "Company", "Type", "Prediction",
        "Fraud Score", "Risk", "Confidence"
    ])

    predictions = (
        Prediction.objects
        .filter(job__created_by=request.user)
        .select_related("job")
        .order_by("-created_at")
    )
    for prediction in predictions:
        writer.writerow([
            prediction.created_at.strftime("%Y-%m-%d %H:%M:%S"),
            prediction.job.title,
            prediction.job.company_name,
            prediction.job.get_job_type_display(),
            prediction.prediction,
            f"{prediction.fraud_score:.2f}",
            prediction.risk_level,
            f"{prediction.confidence:.2f}",
        ])

    filename = f"fraud_predictions_{request.user.id}.csv"
    content = buffer.getvalue().encode("utf-8-sig")
    _save_report(request.user, "CSV", filename, content)

    response = HttpResponse(content, content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = f'attachment; filename="{filename}"'
    return response


@login_required
def export_predictions_pdf(request):
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=30,
        leftMargin=30,
        topMargin=30,
        bottomMargin=30,
    )
    styles = getSampleStyleSheet()
    story = [
        Paragraph("AI Fake Job & Internship Detection Report", styles["Title"]),
        Spacer(1, 8),
        Paragraph(
            f"Generated for {request.user.get_full_name() or request.user.username}",
            styles["BodyText"],
        ),
        Spacer(1, 12),
    ]

    predictions = (
        Prediction.objects
        .filter(job__created_by=request.user)
        .select_related("job")
        .order_by("-created_at")
    )
    data = [["Job", "Result", "Score", "Risk"]]
    for prediction in predictions[:100]:
        data.append([
            Paragraph(prediction.job.title[:50], styles["BodyText"]),
            prediction.prediction,
            f"{prediction.fraud_score:.2f}%",
            prediction.risk_level,
        ])

    if len(data) == 1:
        data.append(["No predictions yet", "-", "-", "-"])

    table = Table(data, colWidths=[260, 80, 70, 70], repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0b1f3a")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 7),
        ("TOPPADDING", (0, 0), (-1, 0), 7),
    ]))
    story.extend([table, Spacer(1, 15), Paragraph(
        "Generated by AI FraudGuard. Always independently verify an employer before sharing sensitive information.",
        styles["BodyText"],
    )])
    doc.build(story)

    content = buffer.getvalue()
    filename = f"AI_Fraud_Detection_Report_{request.user.id}.pdf"
    _save_report(request.user, "PDF", filename, content)

    response = HttpResponse(content, content_type="application/pdf")
    response["Content-Disposition"] = f'attachment; filename="{filename}"'
    return response


@login_required
def report_history(request):
    pdf_reports, from_date, to_date = _filtered_reports(request, "PDF")
    csv_reports, _, _ = _filtered_reports(request, "CSV")

    return render(request, "reports/report_history.html", {
        "pdf_reports": pdf_reports[:3],
        "csv_reports": csv_reports[:3],
        "pdf_total": pdf_reports.count(),
        "csv_total": csv_reports.count(),
        "from_date": from_date,
        "to_date": to_date,
    })


@login_required
def report_records(request, report_type):
    report_type = str(report_type or "").upper()
    if report_type not in {"PDF", "CSV"}:
        messages.error(request, "Invalid report type.")
        return redirect("report_history")

    reports, from_date, to_date = _filtered_reports(request, report_type)

    return render(request, "reports/report_records.html", {
        "reports": reports,
        "report_type": report_type,
        "from_date": from_date,
        "to_date": to_date,
        "total_reports": reports.count(),
    })


@login_required
def view_report(request, report_id):
    report = get_object_or_404(
        Report,
        id=report_id,
        user=request.user,
    )

    if not report.file:
        raise Http404("Report file not found.")

    import os

    filename = os.path.basename(
        report.file_name or report.file.name
    )

    try:
        with report.file.open("rb") as file:
            content = file.read()
    except OSError:
        raise Http404("Unable to open report file.")

    if report.report_type == "CSV":
        try:
            decoded_content = content.decode(
                "utf-8-sig",
                errors="replace",
            )
            rows = list(
                csv.reader(io.StringIO(decoded_content))
            )
        except (ValueError, csv.Error):
            raise Http404("Unable to read CSV report.")

        headers = rows[0] if rows else []
        data = rows[1:] if len(rows) > 1 else []

        return render(
            request,
            "reports/csv_view.html",
            {
                "report": report,
                "headers": headers,
                "rows": data,
            },
        )

    if report.report_type == "PDF":
        response = HttpResponse(
            content,
            content_type="application/pdf",
        )
        response["Content-Disposition"] = (
            f'inline; filename="{filename}"'
        )
        response["X-Content-Type-Options"] = "nosniff"
        return response

    raise Http404("Invalid report type.")

@login_required
def raw_report_pdf(request, report_id):
    report = Report.objects.filter(
        id=report_id,
        user=request.user,
        report_type="PDF",
    ).first()

    if report is None or not report.file:
        messages.error(request, "The requested PDF report is no longer available.")
        return redirect("report_records", report_type="PDF")

    try:
        report.file.open("rb")
    except OSError:
        messages.error(request, "PDF report could not be opened.")
        return redirect("report_records", report_type="PDF")

    response = FileResponse(
        report.file,
        content_type="application/pdf",
    )
    import os
    filename = os.path.basename(report.file_name or "AI_FraudGuard_Report.pdf")
    response["Content-Disposition"] = f'inline; filename="{filename}"'
    response["X-Content-Type-Options"] = "nosniff"
    return response


@login_required
def download_report(request, report_id):
    report = Report.objects.filter(
        id=report_id,
        user=request.user,
    ).first()

    if report is None:
        messages.error(request, "The requested report record was not found.")
        return redirect("report_history")

    if not report.file:
        messages.error(request, "This report file is unavailable.")
        return redirect("report_records", report_type=report.report_type)

    try:
        report.file.open("rb")
        content = report.file.read()
    except OSError:
        messages.error(request, "Report file could not be downloaded.")
        return redirect("report_records", report_type=report.report_type)
    finally:
        try:
            report.file.close()
        except Exception:
            pass

    content_type = (
        "application/pdf"
        if report.report_type == "PDF"
        else "text/csv; charset=utf-8"
    )
    response = HttpResponse(content, content_type=content_type)
    response["Content-Disposition"] = f'attachment; filename="{report.file_name}"'
    return response


@login_required
def clear_report_history(request):
    report_type = request.GET.get("type", "PDF").strip().upper()
    if report_type not in {"PDF", "CSV"}:
        report_type = "PDF"

    reports = (
        Report.objects
        .filter(user=request.user, report_type=report_type)
        .order_by("-created_at")
    )

    if request.method == "POST":
        action = request.POST.get("action", "")

        if action == "clear_all":
            report_ids = list(reports.values_list("id", flat=True))
            for report in reports:  # delete stored files as well
                if report.file:
                    report.file.delete(save=False)
            if report_ids:
                Report.objects.filter(id__in=report_ids).delete()
            messages.success(request, f"All {report_type} report history has been cleared.")
            return redirect("report_records", report_type=report_type)

        if action == "delete_one":
            report_id = request.POST.get("report_id")
            report = Report.objects.filter(
                id=report_id,
                user=request.user,
                report_type=report_type,
            ).first()
            if report:
                if report.file:
                    report.file.delete(save=False)
                report.delete()
                messages.success(request, f"{report_type} report record deleted successfully.")
            else:
                messages.error(request, "The selected report record was not found.")
            return redirect("report_records", report_type=report_type)

        messages.error(request, "Invalid history action.")
        return redirect("report_records", report_type=report_type)

    return render(request, "reports/report_clear_history.html", {
        "reports": reports,
        "report_type": report_type,
    })


@login_required
def delete_report(request, report_id):
    report = Report.objects.filter(
        id=report_id,
        user=request.user,
    ).first()

    if report is None:
        messages.error(request, "The requested report record was not found.")
        return redirect("report_history")

    report_type = report.report_type

    if request.method != "POST":
        messages.error(request, "Report deletion must be submitted from the delete button.")
        return redirect("report_records", report_type=report_type)

    if report.file:
        report.file.delete(save=False)
    report.delete()
    messages.success(request, f"{report_type} report record deleted successfully.")
    return redirect("report_records", report_type=report_type)



@login_required
def view_csv_report(request, report_id):
    report = Report.objects.filter(
        id=report_id,
        user=request.user,
        report_type="CSV"
    ).first()

    if report is None or not report.file:
        messages.error(request, "CSV report was not found.")
        return redirect("report_records", report_type="CSV")

    try:
        with report.file.open("rb") as file:
            content = file.read()

        decoded_content = content.decode("utf-8-sig", errors="replace")
        rows = list(csv.reader(io.StringIO(decoded_content)))

    except (OSError, ValueError):
        messages.error(request, "Unable to read the CSV report.")
        return redirect("report_records", report_type="CSV")

    return render(request, "reports/csv_preview.html", {
        "report": report,
        "rows": rows,
    })
