from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import URLScan
from .utils import analyze_url


class URLAnalysisTests(TestCase):
    def test_https_url_without_flags_is_safe(self):
        result = analyze_url("https://example.com/jobs/python")
        self.assertEqual(result["result"], "SAFE")
        self.assertTrue(result["is_https"])

    def test_suspicious_url_is_flagged(self):
        result = analyze_url("http://bit.ly/job-offer-payment")
        self.assertIn(result["result"], {"SUSPICIOUS", "HIGH RISK"})
        self.assertTrue(result["red_flags"])

    def test_scan_flow_saves_and_renders_result(self):
        user = User.objects.create_user("urluser", "url@example.com", "StrongPass123!")
        self.client.force_login(user)
        response = self.client.post(reverse("scan_url"), {"url": "https://example.com/jobs/python"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(URLScan.objects.count(), 1)
        self.assertContains(response, "URL security scan completed.")
