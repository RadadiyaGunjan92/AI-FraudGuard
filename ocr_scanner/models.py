from django.db import models
from django.contrib.auth.models import User


class OCRScan(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="ocr_scans"
    )

    image = models.ImageField(upload_to="ocr/")
    extracted_text = models.TextField(blank=True, null=True)

    prediction = models.CharField(
        max_length=20,
        blank=True,
        null=True
    )

    fraud_score = models.FloatField(default=0.0)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"OCR Scan #{self.id}"