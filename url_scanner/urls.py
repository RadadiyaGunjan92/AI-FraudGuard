# from django.urls import path
# from . import views
# urlpatterns=[path("",views.scan_url,name="url_scanner"),path("scan/",views.scan_url,name="scan_url")]


from django.urls import path

from . import views


urlpatterns = [
    path(
        "",
        views.scan_url,
        name="url_scanner"
    ),

    path(
        "scan/",
        views.scan_url,
        name="scan_url"
    ),

    # View previous URL scan result
    path(
        "result/<int:scan_id>/",
        views.url_result,
        name="url_result"
    ),
]