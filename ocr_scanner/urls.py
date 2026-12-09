# from django.urls import path
# from . import views
# urlpatterns=[path("",views.scan_document,name="ocr_scanner"),path("scan/",views.scan_document,name="ocr_scan")]

from django.urls import path

from . import views


urlpatterns = [
    path("", views.scan_document, name="ocr_scanner"),
    path("scan/", views.scan_document, name="ocr_scan"),

    # View previous OCR result
    path(
        "result/<int:scan_id>/",
        views.ocr_result,
        name="ocr_result"
    ),
]