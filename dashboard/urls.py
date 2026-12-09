from django.urls import path

from . import views


urlpatterns = [

    # =========================================================
    # ADMIN DASHBOARD
    # =========================================================

    path(
        "",
        views.admin_dashboard,
        name="admin_dashboard"
    ),


    # =========================================================
    # USER MANAGEMENT
    # =========================================================

    path(
        "users/",
        views.admin_users,
        name="admin_users"
    ),

    path(
        "users/add/",
        views.admin_user_create,
        name="admin_user_add"
    ),

    path(
        "users/<int:user_id>/edit/",
        views.admin_user_edit,
        name="admin_user_edit"
    ),

    path(
        "users/<int:user_id>/delete/",
        views.admin_user_delete,
        name="admin_user_delete"
    ),


    # =========================================================
    # PREDICTIONS
    # =========================================================

    path(
        "predictions/",
        views.admin_predictions,
        name="admin_predictions"
    ),

    path(
        "predictions/<int:prediction_id>/delete/",
        views.delete_prediction,
        name="delete_prediction"
    ),


    # =========================================================
    # URL SCANS
    # =========================================================

    path(
        "url-scans/",
        views.admin_url_scans,
        name="admin_url_scans"
    ),

    path(
        "url-scans/<int:scan_id>/delete/",
        views.delete_url_scan,
        name="delete_url_scan"
    ),

]