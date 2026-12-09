from django.db import models
from django.contrib.auth.models import User


class JobPosting(models.Model):
    JOB_TYPE_CHOICES = [
        ("JOB", "Job"),
        ("INTERNSHIP", "Internship"),
    ]

    title = models.CharField(max_length=255)
    company_name = models.CharField(max_length=255)
    job_type = models.CharField(
        max_length=20,
        choices=JOB_TYPE_CHOICES,
        default="JOB"
    )

    description = models.TextField()
    requirements = models.TextField(blank=True, null=True)
    salary = models.CharField(max_length=100, blank=True, null=True)
    location = models.CharField(max_length=255, blank=True, null=True)
    experience = models.CharField(max_length=100, blank=True, null=True)
    education = models.CharField(max_length=255, blank=True, null=True)

    contact_email = models.EmailField(blank=True, null=True)
    contact_phone = models.CharField(max_length=30, blank=True, null=True)
    application_url = models.URLField(blank=True, null=True)

    created_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="job_postings"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} - {self.company_name}"


class Prediction(models.Model):
    RESULT_CHOICES = [
        ("GENUINE", "Genuine"),
        ("SUSPICIOUS", "Suspicious"),
        ("FAKE", "Fake"),
    ]

    RISK_CHOICES = [
        ("LOW", "Low"),
        ("MEDIUM", "Medium"),
        ("HIGH", "High"),
    ]

    job = models.ForeignKey(
        JobPosting,
        on_delete=models.CASCADE,
        related_name="predictions"
    )

    prediction = models.CharField(
        max_length=20,
        choices=RESULT_CHOICES
    )

    fraud_score = models.FloatField(default=0.0)
    confidence = models.FloatField(default=0.0)

    risk_level = models.CharField(
        max_length=20,
        choices=RISK_CHOICES
    )

    explanation = models.TextField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.job.title} - {self.prediction}"


class FraudFlag(models.Model):
    FLAG_TYPE_CHOICES = [
        ("RED", "Red Flag"),
        ("GREEN", "Green Flag"),
    ]

    prediction = models.ForeignKey(
        Prediction,
        on_delete=models.CASCADE,
        related_name="fraud_flags"
    )

    flag_type = models.CharField(
        max_length=10,
        choices=FLAG_TYPE_CHOICES
    )

    message = models.CharField(max_length=500)

    severity = models.CharField(
        max_length=20,
        default="MEDIUM"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.message
    
class ModelMetric(models.Model):
    model_name = models.CharField(max_length=100)

    accuracy = models.FloatField(default=0.0)
    precision = models.FloatField(default=0.0)
    recall = models.FloatField(default=0.0)
    f1_score = models.FloatField(default=0.0)
    roc_auc = models.FloatField(default=0.0)

    trained_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.model_name