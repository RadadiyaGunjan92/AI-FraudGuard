from django.db import models
from django.contrib.auth.models import User
from detector.models import Prediction


class Report(models.Model):

    REPORT_TYPE_CHOICES = [
        ("PDF", "PDF Report"),
        ("CSV", "CSV Report"),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="generated_reports"
    )

    report_type = models.CharField(
        max_length=10,
        choices=REPORT_TYPE_CHOICES,
        default="PDF"
    )

    file = models.FileField(
        upload_to="reports/",
        blank=True,
        null=True
    )

    file_name = models.CharField(
        max_length=255,
        default="generated_report"
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"{self.report_type} - {self.file_name}"