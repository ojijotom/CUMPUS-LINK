
from django.urls import path
from django.contrib.auth.views import LogoutView

from . import views

app_name = "accounts"

urlpatterns = [
    # Authentication
    path("register/", views.register, name="register"),
    path("login/", views.login_view, name="login"),
    path(
        "logout/",
        LogoutView.as_view(),
        name="logout"
    ),

    # Vendor applications
    path(
        "vendor/apply/",
        views.vendor_application,
        name="vendor_application"
    ),

    # Admin vendor management
    path(
        "admin/vendors/",
        views.vendor_management,
        name="vendor_management"
    ),
    path(
        "admin/vendors/<int:application_id>/approve/",
        views.approve_vendor_application,
        name="approve_vendor_application"
    ),
    path(
        "admin/vendors/<int:application_id>/reject/",
        views.reject_vendor_application,
        name="reject_vendor_application"
    ),
]
