from django.urls import path
from . import views
urlpatterns=[path("analyze/",views.analyze_job,name="analyze_job"),path("result/<int:prediction_id>/",views.prediction_result,name="prediction_result")]
