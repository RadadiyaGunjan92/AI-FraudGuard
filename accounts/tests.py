from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse


class AuthenticationFlowTests(TestCase):
    def test_register_creates_account_and_redirects(self):
        response = self.client.post(reverse("register"), {
            "first_name": "Test", "last_name": "User", "username": "testuser",
            "email": "test@example.com", "password1": "StrongPass123!",
            "password2": "StrongPass123!",
        })
        self.assertRedirects(response, reverse("login"))
        self.assertTrue(User.objects.filter(username="testuser").exists())

    @patch("accounts.views.send_login_otp_email")
    def test_send_otp_returns_success_json(self, send_otp):
        user = User.objects.create_user("loginuser", "login@example.com", "StrongPass123!")
        response = self.client.post(reverse("login"), {
            "username": user.username, "password": "StrongPass123!", "action": "send_otp"
        }, HTTP_X_REQUESTED_WITH="XMLHttpRequest")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["success"])
        self.assertEqual(response.json()["email"], user.email)
        send_otp.assert_called_once()

    @patch("accounts.views.send_login_otp_email")
    def test_otp_verification_logs_user_in(self, send_otp):
        user = User.objects.create_user("otpuser", "otp@example.com", "StrongPass123!")
        self.client.post(reverse("login"), {
            "username": user.username, "password": "StrongPass123!", "action": "send_otp"
        })
        otp = self.client.session["login_otp"]
        response = self.client.post(reverse("login"), {"action": "verify_otp", "otp": otp})
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["success"])
        self.assertEqual(int(self.client.session["_auth_user_id"]), user.id)


class ProjectPageSmokeTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            "smoke", "smoke@example.com", "StrongPass123!"
        )
        self.staff = User.objects.create_superuser(
            "staffsmoke", "staff@example.com", "StrongPass123!"
        )

    def test_public_pages_render(self):
        for name in ("home", "login", "register", "forgot_password"):
            with self.subTest(name=name):
                response = self.client.get(reverse(name))
                self.assertEqual(response.status_code, 200)

    def test_authenticated_pages_render(self):
        self.client.force_login(self.user)
        names = (
            "user_dashboard", "analyze_job", "scan_url", "ocr_scanner",
            "analysis_history", "url_scan_history", "profile",
            "edit_profile", "change_password", "reports_dashboard",
            "prediction_history", "report_history",
        )
        for name in names:
            with self.subTest(name=name):
                response = self.client.get(reverse(name))
                self.assertEqual(response.status_code, 200)

    def test_staff_pages_render(self):
        self.client.force_login(self.staff)
        names = (
            "admin_dashboard", "admin_users", "admin_user_add",
            "admin_predictions", "admin_url_scans",
        )
        for name in names:
            with self.subTest(name=name):
                response = self.client.get(reverse(name))
                self.assertEqual(response.status_code, 200)
