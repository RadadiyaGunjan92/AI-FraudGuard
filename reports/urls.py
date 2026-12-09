from django.urls import path
from . import views

urlpatterns = [
    path("", views.reports_dashboard, name="reports_dashboard"),
    path("history/", views.prediction_history, name="prediction_history"),
    path("export/csv/", views.export_predictions_csv, name="export_predictions_csv"),
    path("export/pdf/", views.export_predictions_pdf, name="export_predictions_pdf"),
    path("report-history/", views.report_history, name="report_history"),
    path("report-history/clear/", views.clear_report_history, name="clear_report_history"),
    path("report-history/<str:report_type>/", views.report_records, name="report_records"),
    path("report/<int:report_id>/view/", views.view_report, name="view_report"),
    path("report/<int:report_id>/file/", views.raw_report_pdf, name="raw_report_pdf"),
    path("report/<int:report_id>/download/", views.download_report, name="download_report"),
    path("report/<int:report_id>/delete/", views.delete_report, name="delete_report"),  
    
path(
    "reports/<int:report_id>/csv-view/",
    views.view_csv_report,
    name="view_csv_report",
),


]

