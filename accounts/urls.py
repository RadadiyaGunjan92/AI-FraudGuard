# # from django.urls import path

# # from . import views


# # urlpatterns = [

# #     # =========================
# #     # AUTHENTICATION
# #     # =========================

# #     path(
# #         "register/",
# #         views.register_view,
# #         name="register"
# #     ),

# #     path(
# #         "login/",
# #         views.login_view,
# #         name="login"
# #     ),

# #     path(
# #         "logout/",
# #         views.logout_view,
# #         name="logout"
# #     ),


# #     # =========================
# #     # DASHBOARD
# #     # =========================

# #     path(
# #         "dashboard/",
# #         views.user_dashboard,
# #         name="user_dashboard"
# #     ),


# #     # =========================
# #     # HISTORY
# #     # =========================

# #     path(
# #         "history/",
# #         views.analysis_history,
# #         name="analysis_history"
# #     ),

# #     path(
# #         "clear-history/",
# #         views.clear_history,
# #         name="clear_history"
# #     ),

# #     path(
# #         "delete-history/<str:record_type>/<int:record_id>/",
# #         views.delete_history_record,
# #         name="delete_history_record"
# #     ),


# #     # =========================
# #     # URL HISTORY
# #     # =========================

# #     path(
# #         "url-history/",
# #         views.url_scan_history,
# #         name="url_scan_history"
# #     ),


# #     # =========================
# #     # PROFILE
# #     # =========================

# #     path(
# #         "profile/",
# #         views.profile,
# #         name="profile"
# #     ),

# #     path(
# #         "profile/edit/",
# #         views.edit_profile,
# #         name="edit_profile"
# #     ),

# #     path(
# #         "profile/password/",
# #         views.change_password,
# #         name="change_password"
# #     ),

# # ]






# # =========================================================
# # accounts/urls.py
# # COMPLETE FILE
# # =========================================================

# from django.urls import path

# from . import views


# urlpatterns = [

#     # =====================================================
#     # AUTHENTICATION
#     # =====================================================

#     path(
#         "register/",
#         views.register_view,
#         name="register"
#     ),

#     path(
#         "login/",
#         views.login_view,
#         name="login"
#     ),

#     path(
#         "login/verify-otp/",
#         views.verify_otp,
#         name="verify_login_otp"
#     ),

#     path(
#         "login/resend-otp/",
#         views.resend_login_otp,
#         name="resend_login_otp"
#     ),

#     path(
#         "forgot-password/",
#         views.forgot_password_view,
#         name="forgot_password"
#     ),

#     path(
#         "reset-password/<uidb64>/<token>/",
#         views.reset_password_view,
#         name="reset_password"
#     ),

#     path(
#         "logout/",
#         views.logout_view,
#         name="logout"
#     ),


#     # =====================================================
#     # DASHBOARD
#     # =====================================================

#     path(
#         "dashboard/",
#         views.user_dashboard,
#         name="user_dashboard"
#     ),


#     # =====================================================
#     # HISTORY
#     # =====================================================

#     path(
#         "history/",
#         views.analysis_history,
#         name="analysis_history"
#     ),

#     path(
#         "clear-history/",
#         views.clear_history,
#         name="clear_history"
#     ),

#     path(
#         "delete-history/<str:record_type>/<int:record_id>/",
#         views.delete_history_record,
#         name="delete_history_record"
#     ),


#     # =====================================================
#     # URL HISTORY
#     # =====================================================

#     path(
#         "url-history/",
#         views.url_scan_history,
#         name="url_scan_history"
#     ),


#     # =====================================================
#     # PROFILE
#     # =====================================================

#     path(
#         "profile/",
#         views.profile,
#         name="profile"
#     ),

#     path(
#         "profile/edit/",
#         views.edit_profile,
#         name="edit_profile"
#     ),

#     path(
#         "profile/password/",
#         views.change_password,
#         name="change_password"
#     ),
# ]





# =========================================================
# accounts/urls.py
# COMPLETE MATCHED FILE
# =========================================================

from django.urls import path
from . import views


urlpatterns = [

    # =====================================================
    # AUTHENTICATION
    # =====================================================

    path(
        "register/",
        views.register_view,
        name="register"
    ),

    path(
        "login/",
        views.login_view,
        name="login"
    ),

    path(
        "forgot-password/",
        views.forgot_password,
        name="forgot_password"
    ),

    path(
        "logout/",
        views.logout_view,
        name="logout"
    ),

    # =====================================================
    # DASHBOARD
    # =====================================================

    path(
        "dashboard/",
        views.user_dashboard,
        name="user_dashboard"
    ),

    # =====================================================
    # HISTORY
    # =====================================================

    path(
        "history/",
        views.analysis_history,
        name="analysis_history"
    ),

    path(
        "clear-history/",
        views.clear_history,
        name="clear_history"
    ),

    path(
        "delete-history/<str:record_type>/<int:record_id>/",
        views.delete_history_record,
        name="delete_history_record"
    ),

    # =====================================================
    # URL HISTORY
    # =====================================================

    path(
        "url-history/",
        views.url_scan_history,
        name="url_scan_history"
    ),

    # =====================================================
    # PROFILE
    # =====================================================

    path(
        "profile/",
        views.profile,
        name="profile"
    ),

    path(
        "profile/edit/",
        views.edit_profile,
        name="edit_profile"
    ),

    path(
        "profile/password/",
        views.change_password,
        name="change_password"
    ),
]