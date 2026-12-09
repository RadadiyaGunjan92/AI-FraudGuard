from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.shortcuts import render, get_object_or_404, redirect

from .forms import URLScanForm
from .models import URLScan
from .utils import analyze_url


# ==========================================================
# NORMALIZE URL RESULT
# ==========================================================

def normalize_url_result(result):
    """
    Convert all URL results into:
    GENUINE / SUSPICIOUS / FAKE
    """

    result = str(result or "").strip().upper()

    if result in [
        "SAFE",
        "GENUINE",
        "LEGITIMATE",
    ]:
        return "GENUINE"

    if result in [
        "SUSPICIOUS",
        "WARNING",
        "REVIEW",
    ]:
        return "SUSPICIOUS"

    if result in [
        "DANGEROUS",
        "FAKE",
        "FRAUD",
        "FRAUDULENT",
        "HIGH RISK",
    ]:
        return "FAKE"

    # Unknown result
    return "SUSPICIOUS"


# ==========================================================
# URL SCAN
# ==========================================================

@login_required
def scan_url(request):

    form = URLScanForm(
        request.POST or None
    )

    if request.method == "POST" and form.is_valid():

        url = form.cleaned_data["url"]

        # Analyze URL. Keep the user on the scanner page if analysis fails.
        try:
            a = analyze_url(url)
        except Exception as exc:
            messages.error(request, f"URL analysis failed: {exc}")
            return render(request, "url_scanner/scanner.html", {"form": form})

        # Normalize result before saving
        normalized_result = normalize_url_result(
            a.get("result")
        )

        # Save scan result
        scan = URLScan.objects.create(

            user=request.user,

            url=url,

            is_https=a["is_https"],

            domain=a["domain"],

            domain_suspicious=a["domain_suspicious"],

            risk_score=a["risk_score"],

            result=normalized_result,

            details=" | ".join(
                [f"[RED] {flag}" for flag in a["red_flags"]]
                + [f"[GREEN] {flag}" for flag in a["green_flags"]]
            )
        )

        messages.success(
            request,
            "URL security scan completed."
        )

        # Calculate risk level
        if scan.risk_score < 25:
            risk_level = "LOW"

        elif scan.risk_score < 60:
            risk_level = "MEDIUM"

        else:
            risk_level = "HIGH"

        # Message
        if normalized_result == "GENUINE":

            message = (
                "This URL appears to be genuine "
                "based on the security analysis."
            )

            recommendation = (
                "You can proceed with caution, but always "
                "verify the job or internship through the "
                "company's official website."
            )

        elif normalized_result == "FAKE":

            message = (
                "This URL contains potentially fraudulent "
                "or dangerous indicators."
            )

            recommendation = (
                "Avoid entering personal, banking or payment "
                "information and do not pay any registration "
                "or security fee."
            )

        else:

            message = (
                "This URL contains suspicious indicators "
                "that require additional verification."
            )

            recommendation = (
                "Verify the company, domain and job posting "
                "before submitting personal information."
            )

        return render(
            request,
            "url_scanner/result.html",
            {
                "scan": scan,
                "result": normalized_result,
                "risk_level": risk_level,
                "red_flags": a["red_flags"],
                "green_flags": a["green_flags"],
                "message": message,
                "recommendation": recommendation,
            }
        )

    return render(
        request,
        "url_scanner/scanner.html",
        {
            "form": form
        }
    )


# ==========================================================
# VIEW PREVIOUS URL RESULT
# ==========================================================

@login_required
def url_result(request, scan_id):

    scan = URLScan.objects.filter(
        id=scan_id,
        user=request.user
    ).first()
    if scan is None:
        messages.error(request, "This URL scan record is no longer available.")
        return redirect("analysis_history")

    # ======================================================
    # NORMALIZE OLD DATABASE RESULT
    # ======================================================

    result = normalize_url_result(
        scan.result
    )

    # ======================================================
    # RISK LEVEL
    # ======================================================

    if scan.risk_score is not None:

        if scan.risk_score < 25:
            risk_level = "LOW"

        elif scan.risk_score < 60:
            risk_level = "MEDIUM"

        else:
            risk_level = "HIGH"

    else:

        risk_level = "LOW"

    # ======================================================
    # SEPARATE SAVED DETAILS
    # ======================================================

    red_flags = []
    green_flags = []

    if scan.details:
        details = [
            item.strip()
            for item in scan.details.split("|")
            if item.strip()
        ]

        legacy_red_words = (
            "does not use https", "ip address", "shortening service",
            "suspicious keywords", "unusually high", "unusually long",
            "embedded username/password", "suspicious", "blacklist",
            "dangerous", "invalid", "red flag"
        )

        for item in details:
            upper = item.upper()
            if upper.startswith("[RED]"):
                red_flags.append(item[5:].strip())
            elif upper.startswith("[GREEN]"):
                green_flags.append(item[7:].strip())
            elif any(word in item.lower() for word in legacy_red_words):
                red_flags.append(item)
            else:
                green_flags.append(item)

    # ======================================================
    # RESULT MESSAGE
    # ======================================================

    if result == "GENUINE":

        message = (
            "This URL appears to be genuine "
            "based on the security analysis."
        )

        recommendation = (
            "You can proceed with caution, but always verify "
            "the job or internship through the company's "
            "official website."
        )

    elif result == "FAKE":

        message = (
            "This URL contains potentially fraudulent "
            "or dangerous indicators."
        )

        recommendation = (
            "Avoid entering personal, banking or payment "
            "information and do not pay any registration "
            "or security fee."
        )

    else:

        message = (
            "This URL contains suspicious indicators "
            "that require additional verification."
        )

        recommendation = (
            "Verify the company, domain and job posting "
            "before submitting personal information."
        )

    # ======================================================
    # RENDER
    # ======================================================

    return render(
        request,
        "url_scanner/result.html",
        {
            "scan": scan,
            "result": result,
            "risk_level": risk_level,
            "red_flags": red_flags,
            "green_flags": green_flags,
            "message": message,
            "recommendation": recommendation,
        }
    )