from django.urls import path
from . import views

urlpatterns = [
    path("", views.picker, name="picker"),
    path("check/<slug:loan_type>/", views.check, name="check"),
]