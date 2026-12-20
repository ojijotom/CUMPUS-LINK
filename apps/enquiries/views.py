from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST

from apps.marketplace.models import Listing
from apps.marketplace.views import approved_vendor_required
from apps.notifications.models import Notification

from .models import Enquiry
from .forms import EnquiryForm


# ==========================================
# CUSTOMER DASHBOARD
# ==========================================

@login_required
def customer_dashboard(request):

    enquiries = Enquiry.objects.filter(
        sender=request.user
    ).select_related(
        "listing",
        "listing__vendor"
    ).order_by("-created_at")

    notifications = Notification.objects.filter(
        recipient=request.user
    ).order_by("-created_at")

    context = {
        "total_count": enquiries.count(),

        "new_count": enquiries.filter(
            status=Enquiry.Status.NEW
        ).count(),

        "responded_count": enquiries.filter(
            status=Enquiry.Status.RESPONDED
        ).count(),

        "closed_count": enquiries.filter(
            status=Enquiry.Status.CLOSED
        ).count(),

        "unread_count": notifications.filter(
            is_read=False
        ).count(),

        "recent_enquiries": enquiries[:5],

        "recent_notifications": notifications[:5],
    }

    return render(
        request,
        "enquiries/customer_dashboard.html",
        context
    )


# ==========================================
# SEND ENQUIRY
# ==========================================

@login_required
def send_enquiry(request, slug):

    listing = get_object_or_404(
        Listing,
        slug=slug,
        status=Listing.Status.PUBLISHED
    )

    if listing.vendor == request.user:

        messages.error(
            request,
            "You cannot enquire about your own listing."
        )

        return redirect(
            "marketplace:listing_detail",
            slug=listing.slug
        )

    if request.method == "POST":

        form = EnquiryForm(request.POST)

        if form.is_valid():

            with transaction.atomic():

                enquiry = form.save(commit=False)
                enquiry.listing = listing
                enquiry.sender = request.user
                enquiry.status = Enquiry.Status.NEW
                enquiry.save()

                Notification.objects.create(
                    recipient=listing.vendor,
                    notification_type=Notification.Type.ENQUIRY,
                    title="New Customer Enquiry",
                    message=(
                        f"{request.user.username} sent you an "
                        f"enquiry about {listing.title}."
                    ),
                    link=reverse(
                        "enquiries:seller_enquiries"
                    )
                )

            messages.success(
                request,
                "Your enquiry has been sent successfully."
            )

            return redirect("enquiries:my_enquiries")

    else:
        form = EnquiryForm()

    return render(
        request,
        "enquiries/send_enquiry.html",
        {
            "form": form,
            "listing": listing,
        }
    )


# ==========================================
# BUYER - MY ENQUIRIES
# ==========================================

@login_required
def my_enquiries(request):

    enquiries = Enquiry.objects.filter(
        sender=request.user
    ).select_related(
        "listing",
        "listing__vendor"
    ).order_by("-created_at")

    context = {
        "enquiries": enquiries,
        "total_count": enquiries.count(),

        "new_count": enquiries.filter(
            status=Enquiry.Status.NEW
        ).count(),

        "responded_count": enquiries.filter(
            status=Enquiry.Status.RESPONDED
        ).count(),

        "closed_count": enquiries.filter(
            status=Enquiry.Status.CLOSED
        ).count(),
    }

    return render(
        request,
        "enquiries/my_enquiries.html",
        context
    )


# ==========================================
# SELLER - MANAGE ENQUIRIES
# ==========================================

@approved_vendor_required
def seller_enquiries(request):

    enquiries = Enquiry.objects.filter(
        listing__vendor=request.user
    ).select_related(
        "listing",
        "sender"
    ).order_by("-created_at")

    context = {
        "enquiries": enquiries,
        "total_count": enquiries.count(),

        "new_count": enquiries.filter(
            status=Enquiry.Status.NEW
        ).count(),

        "responded_count": enquiries.filter(
            status=Enquiry.Status.RESPONDED
        ).count(),

        "closed_count": enquiries.filter(
            status=Enquiry.Status.CLOSED
        ).count(),
    }

    return render(
        request,
        "enquiries/seller_enquiries.html",
        context
    )


# ==========================================
# SELLER - REPLY TO ENQUIRY
# ==========================================

@approved_vendor_required
@require_POST
def reply_enquiry(request, enquiry_id):

    enquiry = get_object_or_404(
        Enquiry,
        id=enquiry_id,
        listing__vendor=request.user
    )

    if enquiry.status == Enquiry.Status.CLOSED:

        messages.error(
            request,
            "You cannot reply to a closed enquiry."
        )

        return redirect("enquiries:seller_enquiries")

    reply = request.POST.get(
        "seller_reply", ""
    ).strip()

    if not reply:

        messages.error(
            request,
            "Please enter a response."
        )

        return redirect("enquiries:seller_enquiries")

    with transaction.atomic():

        enquiry.seller_reply = reply
        enquiry.status = Enquiry.Status.RESPONDED
        enquiry.replied_at = timezone.now()

        enquiry.save(
            update_fields=[
                "seller_reply",
                "status",
                "replied_at",
                "updated_at",
            ]
        )

        Notification.objects.create(
            recipient=enquiry.sender,
            notification_type=Notification.Type.REPLY,
            title="Vendor Responded to Your Enquiry",
            message=(
                f"The vendor has responded to your "
                f"enquiry about {enquiry.listing.title}."
            ),
            link=reverse("enquiries:my_enquiries")
        )

    messages.success(
        request,
        "Your response has been sent successfully."
    )

    return redirect("enquiries:seller_enquiries")


# ==========================================
# SELLER - CLOSE ENQUIRY
# ==========================================

@approved_vendor_required
@require_POST
def close_enquiry(request, enquiry_id):

    enquiry = get_object_or_404(
        Enquiry,
        id=enquiry_id,
        listing__vendor=request.user
    )

    if enquiry.status == Enquiry.Status.CLOSED:

        messages.info(
            request,
            "This enquiry is already closed."
        )

        return redirect("enquiries:seller_enquiries")

    with transaction.atomic():

        enquiry.status = Enquiry.Status.CLOSED

        enquiry.save(
            update_fields=[
                "status",
                "updated_at",
            ]
        )

        Notification.objects.create(
            recipient=enquiry.sender,
            notification_type=Notification.Type.SYSTEM,
            title="Enquiry Closed",
            message=(
                f"Your enquiry about "
                f"{enquiry.listing.title} has been closed "
                f"by the vendor."
            ),
            link=reverse("enquiries:my_enquiries")
        )

    messages.success(
        request,
        "Enquiry closed successfully."
    )

    return redirect("enquiries:seller_enquiries")