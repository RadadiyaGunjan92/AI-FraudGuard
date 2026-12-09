from django.contrib import admin
from django.urls import include, path
from django.conf import settings
from django.conf.urls.static import static
from django.shortcuts import render, redirect


def home(request):
    if request.user.is_authenticated:
        return redirect("user_dashboard")
    return render(request, "landing.html")


urlpatterns = [
    path("", home, name="home"),
    path("admin/", admin.site.urls),
    path("accounts/", include("accounts.urls")),
    path("detector/", include("detector.urls")),
    path("url-scanner/", include("url_scanner.urls")),
    path("ocr-scanner/", include("ocr_scanner.urls")),
    path("reports/", include("reports.urls")),
    path("admin-dashboard/", include("dashboard.urls")),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
