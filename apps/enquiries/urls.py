from django.urls import path
from . import views

app_name = "enquiries"

urlpatterns = [

    path(
        "dashboard/",
        views.customer_dashboard,
        name="customer_dashboard"
    ),

    path(
        "send/<slug:slug>/",
        views.send_enquiry,
        name="send_enquiry"
    ),

    path(
        "my-enquiries/",
        views.my_enquiries,
        name="my_enquiries"
    ),

    path(
        "seller/",
        views.seller_enquiries,
        name="seller_enquiries"
    ),

    path(
        "reply/<int:enquiry_id>/",
        views.reply_enquiry,
        name="reply_enquiry"
    ),

    path(
        "close/<int:enquiry_id>/",
        views.close_enquiry,
        name="close_enquiry"
    ),

]