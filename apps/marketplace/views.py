
from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import render, get_object_or_404, redirect

from .forms import ListingForm
from .models import Category, Listing


def approved_vendor_required(view_func):

    @login_required
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):

        allowed_roles = [
            "STUDENT_VENDOR",
            "BUSINESS_VENDOR",
        ]

        if request.user.role not in allowed_roles:
            messages.warning(
                request,
                "You need an approved vendor account to access seller tools."
            )
            return redirect("accounts:vendor_application")

        return view_func(request, *args, **kwargs)

    return wrapper


def home(request):
    search_query = request.GET.get("q", "").strip()

    listings = Listing.objects.filter(
        status=Listing.Status.PUBLISHED
    ).select_related("category", "vendor")

    if search_query:
        listings = listings.filter(
            Q(title__icontains=search_query)
            | Q(description__icontains=search_query)
            | Q(category__name__icontains=search_query)
        )

    categories = Category.objects.filter(is_active=True)

    context = {
        "categories": categories,
        "featured_listings": listings[:6],
        "search_query": search_query,
    }

    return render(request, "marketplace/home.html", context)


def listing_detail(request, slug):
    listing = get_object_or_404(
        Listing.objects.select_related("vendor", "category"),
        slug=slug,
        status=Listing.Status.PUBLISHED
    )

    related_listings = Listing.objects.filter(
        category=listing.category,
        status=Listing.Status.PUBLISHED
    ).exclude(pk=listing.pk)[:4]

    context = {
        "listing": listing,
        "related_listings": related_listings,
    }

    return render(request, "marketplace/listing_detail.html", context)


@approved_vendor_required
def seller_dashboard(request):
    my_listings = Listing.objects.filter(
        vendor=request.user
    ).select_related("category").order_by("-created_at")

    context = {
        "my_listings": my_listings,
        "total_listings": my_listings.count(),
        "published_listings": my_listings.filter(
            status=Listing.Status.PUBLISHED
        ).count(),
        "draft_listings": my_listings.filter(
            status=Listing.Status.DRAFT
        ).count(),
        "archived_listings": my_listings.filter(
            status=Listing.Status.ARCHIVED
        ).count(),
    }

    return render(
        request,
        "marketplace/seller_dashboard.html",
        context
    )


@approved_vendor_required
def create_listing(request):
    if request.method == "POST":
        form = ListingForm(request.POST, request.FILES)

        if form.is_valid():
            listing = form.save(commit=False)
            listing.vendor = request.user
            listing.save()

            messages.success(
                request,
                "Your listing has been created successfully!"
            )

            return redirect("marketplace:seller_dashboard")

    else:
        form = ListingForm()

    return render(
        request,
        "marketplace/create_listing.html",
        {"form": form}
    )


@approved_vendor_required
def edit_listing(request, slug):
    listing = get_object_or_404(
        Listing,
        slug=slug,
        vendor=request.user
    )

    if request.method == "POST":
        form = ListingForm(
            request.POST,
            request.FILES,
            instance=listing
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Your listing has been updated successfully!"
            )

            return redirect("marketplace:seller_dashboard")

    else:
        form = ListingForm(instance=listing)

    context = {
        "form": form,
        "listing": listing,
    }

    return render(
        request,
        "marketplace/edit_listing.html",
        context
    )
