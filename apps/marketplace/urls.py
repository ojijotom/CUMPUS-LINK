
from django.urls import path
from . import views

app_name = "marketplace"

urlpatterns = [
    path("", views.home, name="home"),

    path(
        "listing/<slug:slug>/",
        views.listing_detail,
        name="listing_detail"
    ),

    path(
        "seller/dashboard/",
        views.seller_dashboard,
        name="seller_dashboard"
    ),

    path(
        "seller/create/",
        views.create_listing,
        name="create_listing"
    ),

    path(
        "seller/edit/<slug:slug>/",
        views.edit_listing,
        name="edit_listing"
    ),
]