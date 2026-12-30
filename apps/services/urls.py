
from django.urls import path

from . import views

app_name = "services"

urlpatterns = [
    path(
        "dashboard/",
        views.service_dashboard,
        name="service_dashboard"
    ),

    path(
        "create/<slug:slug>/",
        views.create_service_profile,
        name="create_service_profile"
    ),

    path(
        "edit/<slug:slug>/",
        views.edit_service_profile,
        name="edit_service_profile"
    ),
]
