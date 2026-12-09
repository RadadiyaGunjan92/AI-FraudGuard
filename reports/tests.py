from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse


class ReportFlowTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("reportuser", "report@example.com", "StrongPass123!")
        self.client.force_login(self.user)

    def test_csv_export_works_without_predictions(self):
        response = self.client.get(reverse("export_predictions_csv"))
        self.assertEqual(response.status_code, 200)
        self.assertIn("text/csv", response["Content-Type"])
        self.assertIn("fraud_predictions_", response["Content-Disposition"])

    def test_pdf_export_works_without_predictions(self):
        response = self.client.get(reverse("export_predictions_pdf"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "application/pdf")
        self.assertIn("AI_Fraud_Detection_Report_", response["Content-Disposition"])
