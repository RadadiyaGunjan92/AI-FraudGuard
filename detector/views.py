from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404, redirect
from .forms import JobAnalysisForm
from .models import JobPosting, Prediction, FraudFlag
from .ml_predictor import predict_text


def explain(job, score):
    text = " ".join(
        [
            job.title,
            job.company_name,
            job.description,
            job.requirements or "",
            job.salary or "",
            job.contact_email or "",
            job.application_url or "",
        ]
    ).lower()
    red = []
    green = []
    phrases = [
        "registration fee",
        "processing fee",
        "training fee",
        "security deposit",
        "application fee",
        "pay money",
        "send money",
        "guaranteed job",
        "guaranteed income",
        "urgent hiring",
        "act now",
        "limited vacancies",
    ]
    for p in phrases:
        if p in text:
            red.append(f"Suspicious phrase detected: '{p}'.")
    if len(job.description) < 100:
        red.append("The opportunity description is unusually short.")
    else:
        green.append("A detailed opportunity description is provided.")
    if job.requirements:
        green.append("Requirements information is provided.")
    else:
        red.append("Requirements information is missing.")
    if job.salary:
        green.append("Salary or stipend information is provided.")
    else:
        red.append("Salary or stipend information is not provided.")
    if job.application_url:
        if job.application_url.lower().startswith("https://"):
            green.append("Application link uses HTTPS.")
        else:
            red.append("Application link does not use HTTPS.")
    else:
        red.append("Application URL is not provided.")
    if job.contact_email and not any(
        x in job.contact_email.lower()
        for x in ["@gmail.com", "@yahoo.com", "@outlook.com", "@hotmail.com"]
    ):
        green.append("A company-domain email address is provided.")
    elif job.contact_email:
        red.append("Application contact uses a free email provider.")
    else:
        red.append("Contact email is not provided.")
    if score >= 70:
        summary = "Multiple indicators suggest a high-risk opportunity. Verify the employer independently and never pay fees to obtain a job or internship."
    elif score >= 40:
        summary = "Some suspicious patterns were detected. Verify the employer, contact details and application process before proceeding."
    else:
        summary = "No major fraud indicators were detected by the current model. Continue to verify the employer before sharing sensitive information."
    return summary, red, green


@login_required
def analyze_job(request):
    form = JobAnalysisForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        job = form.save(commit=False)
        job.created_by = request.user
        job.save()
        text = " ".join(
            str(getattr(job, f) or "")
            for f in [
                "title",
                "company_name",
                "description",
                "requirements",
                "salary",
                "location",
                "experience",
                "education",
            ]
        )
        try:
            prediction, score, confidence, risk, _ = predict_text(text)
        except Exception as e:
            job.delete()
            messages.error(request, f"ML model could not be loaded: {e}")
            return render(request, "detector/analyze.html", {"form": form})
        explanation, red, green = explain(job, score)
        p = Prediction.objects.create(
            job=job,
            prediction=prediction,
            fraud_score=score,
            confidence=confidence,
            risk_level=risk,
            explanation=explanation,
        )
        for flag in red:
            FraudFlag.objects.create(
                prediction=p,
                flag_type="RED",
                severity=(
                    "HIGH"
                    if "fee" in flag.lower() or "pay" in flag.lower()
                    else "MEDIUM"
                ),
                message=flag,
            )
        for flag in green:
            FraudFlag.objects.create(
                prediction=p, flag_type="GREEN", severity="LOW", message=flag
            )
        messages.success(request, "Analysis completed successfully.")
        return redirect("prediction_result", prediction_id=p.id)
    return render(request, "detector/analyze.html", {"form": form})


@login_required
def prediction_result(request, prediction_id):
    p = Prediction.objects.select_related("job").filter(
        id=prediction_id,
        job__created_by=request.user,
    ).first()
    if p is None:
        messages.error(request, "This prediction record is no longer available.")
        return redirect("analysis_history")
    flags = p.fraud_flags.all()
    return render(
        request,
        "detector/result.html",
        {
            "prediction": p,
            "red_flags": flags.filter(flag_type="RED"),
            "green_flags": flags.filter(flag_type="GREEN"),
        },
    )
