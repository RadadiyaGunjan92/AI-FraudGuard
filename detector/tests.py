from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Prediction


class JobAnalysisFlowTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("jobuser", "job@example.com", "StrongPass123!")
        self.client.force_login(self.user)

    @patch("detector.views.predict_text", return_value=("SUSPICIOUS", 55.0, 90.0, "MEDIUM", 0.55))
    def test_analyze_job_creates_prediction_and_result(self, predict):
        response = self.client.post(reverse("analyze_job"), {
            "title": "Python Developer Intern",
            "company_name": "Example Technologies",
            "job_type": "INTERNSHIP",
            "description": "A detailed internship opportunity for Python and Django development with practical projects and mentorship.",
            "requirements": "Python, Django, SQL",
            "salary": "₹15000/month",
            "location": "Ahmedabad",
            "experience": "Fresher",
            "education": "BCA / MCA",
            "contact_email": "hr@example.com",
            "contact_phone": "",
            "application_url": "https://example.com/careers",
        })
        prediction = Prediction.objects.get()
        self.assertRedirects(response, reverse("prediction_result", kwargs={"prediction_id": prediction.id}))
        predict.assert_called_once()

    def test_missing_prediction_redirects_to_history(self):
        response = self.client.get(reverse("prediction_result", kwargs={"prediction_id": 99999}))
        self.assertRedirects(response, reverse("analysis_history"))
