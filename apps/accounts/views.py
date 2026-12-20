
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db import transaction
from django.db.models import Q
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import RegistrationForm, VendorApplicationForm
from .models import User, VendorApplication


# --------------------------------------------------
# STAFF ACCESS PROTECTION
# --------------------------------------------------

def staff_required(view_func):
    return user_passes_test(
        lambda user: user.is_authenticated and user.is_active and user.is_staff
    )(view_func)


# --------------------------------------------------
# USER REGISTRATION
# --------------------------------------------------

def register(request):
    if request.user.is_authenticated:
        return redirect("marketplace:home")

    if request.method == "POST":
        form = RegistrationForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)

            messages.success(
                request,
                "Welcome to CampusLink! Your account has been created."
            )

            return redirect("marketplace:home")
    else:
        form = RegistrationForm()

    return render(request, "accounts/register.html", {"form": form})


# --------------------------------------------------
# USER LOGIN
# --------------------------------------------------

def login_view(request):
    if request.user.is_authenticated:
        return redirect("marketplace:home")

    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)

            messages.success(
                request,
                f"Welcome back, {user.username}!"
            )

            return redirect("marketplace:home")

        messages.error(
            request,
            "Invalid username or password. Please try again."
        )

    return render(request, "accounts/login.html")


# --------------------------------------------------
# VENDOR APPLICATION SUBMISSION
# --------------------------------------------------

@login_required
def vendor_application(request):

    if request.user.role in [
        User.Role.STUDENT_VENDOR,
        User.Role.BUSINESS_VENDOR,
    ]:
        return redirect("marketplace:seller_dashboard")

    pending_application = VendorApplication.objects.filter(
        user=request.user,
        status=VendorApplication.Status.PENDING
    ).first()

    if pending_application:
        return render(
            request,
            "accounts/vendor_application.html",
            {
                "application": pending_application,
                "form": None,
            }
        )

    if request.method == "POST":
        form = VendorApplicationForm(request.POST)

        if form.is_valid():
            application = form.save(commit=False)
            application.user = request.user
            application.status = VendorApplication.Status.PENDING
            application.save()

            messages.success(
                request,
                "Your vendor application has been submitted. "
                "You will receive access to seller tools after approval."
            )

            return redirect("accounts:vendor_application")

    else:
        form = VendorApplicationForm()

    return render(
        request,
        "accounts/vendor_application.html",
        {
            "form": form,
            "application": None,
        }
    )


# --------------------------------------------------
# ADMIN VENDOR MANAGEMENT DASHBOARD
# --------------------------------------------------

@staff_required
def vendor_management(request):

    applications = VendorApplication.objects.select_related(
        "user",
        "reviewed_by"
    ).order_by("-submitted_at")

    search_query = request.GET.get("q", "").strip()
    selected_status = request.GET.get("status", "").upper()

    if search_query:
        applications = applications.filter(
            Q(user__username__icontains=search_query)
            | Q(user__first_name__icontains=search_query)
            | Q(user__last_name__icontains=search_query)
            | Q(user__email__icontains=search_query)
            | Q(organization_name__icontains=search_query)
        )

    valid_statuses = [
        VendorApplication.Status.PENDING,
        VendorApplication.Status.APPROVED,
        VendorApplication.Status.REJECTED,
    ]

    if selected_status in valid_statuses:
        applications = applications.filter(status=selected_status)
    else:
        selected_status = ""

    context = {
        "applications": applications,
        "search_query": search_query,
        "selected_status": selected_status,

        "total_applications": VendorApplication.objects.count(),

        "pending_count": VendorApplication.objects.filter(
            status=VendorApplication.Status.PENDING
        ).count(),

        "approved_count": VendorApplication.objects.filter(
            status=VendorApplication.Status.APPROVED
        ).count(),

        "rejected_count": VendorApplication.objects.filter(
            status=VendorApplication.Status.REJECTED
        ).count(),
    }

    return render(
        request,
        "accounts/admin/vendor_management.html",
        context
    )


# --------------------------------------------------
# APPROVE VENDOR APPLICATION
# --------------------------------------------------

@staff_required
@require_POST
def approve_vendor_application(request, application_id):

    with transaction.atomic():

        application = get_object_or_404(
            VendorApplication.objects.select_for_update().select_related("user"),
            pk=application_id
        )

        if application.status != VendorApplication.Status.PENDING:
            messages.warning(
                request,
                "This application has already been reviewed."
            )
            return redirect("accounts:vendor_management")

        if (
            application.application_type
            == VendorApplication.ApplicationType.STUDENT
        ):
            application.user.role = User.Role.STUDENT_VENDOR

        elif (
            application.application_type
            == VendorApplication.ApplicationType.BUSINESS
        ):
            application.user.role = User.Role.BUSINESS_VENDOR

        application.user.save(update_fields=["role"])

        application.status = VendorApplication.Status.APPROVED
        application.reviewed_at = timezone.now()
        application.reviewed_by = request.user

        application.save(
            update_fields=[
                "status",
                "reviewed_at",
                "reviewed_by",
            ]
        )

    messages.success(
        request,
        f"{application.user.username}'s vendor application was approved."
    )

    return redirect("accounts:vendor_management")


# --------------------------------------------------
# REJECT VENDOR APPLICATION
# --------------------------------------------------

@staff_required
@require_POST
def reject_vendor_application(request, application_id):

    with transaction.atomic():

        application = get_object_or_404(
            VendorApplication.objects.select_for_update(),
            pk=application_id
        )

        if application.status != VendorApplication.Status.PENDING:
            messages.warning(
                request,
                "This application has already been reviewed."
            )
            return redirect("accounts:vendor_management")

        application.status = VendorApplication.Status.REJECTED
        application.reviewed_at = timezone.now()
        application.reviewed_by = request.user

        application.save(
            update_fields=[
                "status",
                "reviewed_at",
                "reviewed_by",
            ]
        )

    messages.warning(
        request,
        "The vendor application has been rejected."
    )

    return redirect("accounts:vendor_management")
