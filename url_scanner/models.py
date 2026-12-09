from django.db import models
from django.contrib.auth.models import User


class URLScan(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="url_scans"
    )

    url = models.URLField(max_length=200)

    is_https = models.BooleanField(default=False)
    domain = models.CharField(max_length=255, blank=True)
    domain_suspicious = models.BooleanField(default=False)

    risk_score = models.FloatField(default=0.0)

    result = models.CharField(
        max_length=20,
        default="UNKNOWN"
    )

    details = models.TextField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.url