from django.contrib import admin
from .models import JobPosting, Prediction, FraudFlag, ModelMetric
admin.site.register([JobPosting,Prediction,FraudFlag,ModelMetric])
