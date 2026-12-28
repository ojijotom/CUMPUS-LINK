
from django.contrib import messages
from django.shortcuts import render, get_object_or_404, redirect

from apps.marketplace.models import Listing
from apps.marketplace.views import approved_vendor_required

from .forms import ServiceProfileForm
from .models import ServiceProfile


@approved_vendor_required
def service_dashboard(request):
    profiles = ServiceProfile.objects.filter(
        provider=request.user
    ).select_related("listing").order_by("-created_at")

    service_listings = Listing.objects.filter(
        vendor=request.user,
        listing_type=Listing.ListingType.SERVICE
    ).order_by("-created_at")

    context = {
        "profiles": profiles,
        "service_listings": service_listings,
        "total_profiles": profiles.count(),
        "available_services": profiles.filter(
            availability=ServiceProfile.Availability.AVAILABLE
        ).count(),
    }

    return render(
        request,
        "services/service_dashboard.html",
        context
    )


@approved_vendor_required
def create_service_profile(request, slug):
    listing = get_object_or_404(
        Listing,
        slug=slug,
        vendor=request.user,
        listing_type=Listing.ListingType.SERVICE
    )

    existing_profile = ServiceProfile.objects.filter(
        listing=listing
    ).first()

    if existing_profile:
        messages.info(
            request,
            "A profile already exists for this service. You can edit it."
        )
        return redirect(
            "services:edit_service_profile",
            slug=listing.slug
        )

    if request.method == "POST":
        form = ServiceProfileForm(request.POST)

        if form.is_valid():
            profile = form.save(commit=False)
            profile.listing = listing
            profile.provider = request.user
            profile.save()

            messages.success(
                request,
                "Your service profile has been created successfully."
            )

            return redirect("services:service_dashboard")

    else:
        form = ServiceProfileForm()

    return render(
        request,
        "services/service_profile_form.html",
        {
            "form": form,
            "listing": listing,
            "page_title": "Create Service Profile",
        }
    )


@approved_vendor_required
def edit_service_profile(request, slug):
    profile = get_object_or_404(
        ServiceProfile.objects.select_related("listing"),
        listing__slug=slug,
        provider=request.user
    )

    if request.method == "POST":
        form = ServiceProfileForm(
            request.POST,
            instance=profile
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Your service profile has been updated successfully."
            )

            return redirect("services:service_dashboard")

    else:
        form = ServiceProfileForm(instance=profile)

    return render(
        request,
        "services/service_profile_form.html",
        {
            "form": form,
            "listing": profile.listing,
            "profile": profile,
            "page_title": "Edit Service Profile",
        }
    )
