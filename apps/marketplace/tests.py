
from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse

from .models import Category, Listing

User = get_user_model()


class MarketplaceAccessTests(TestCase):

    def setUp(self):
        self.customer = User.objects.create_user(
            username="testcustomer",
            email="customer@example.com",
            password="TestPass123!"
        )

    def test_homepage_loads_successfully(self):
        response = self.client.get(reverse("marketplace:home"))
        self.assertEqual(response.status_code, 200)

    def test_anonymous_user_cannot_access_seller_dashboard(self):
        response = self.client.get(reverse("marketplace:seller_dashboard"))

        self.assertRedirects(
            response,
            f"{reverse('accounts:login')}?next="
            f"{reverse('marketplace:seller_dashboard')}"
        )

    def test_customer_is_redirected_from_seller_dashboard(self):
        self.client.login(
            username="testcustomer",
            password="TestPass123!"
        )

        response = self.client.get(reverse("marketplace:seller_dashboard"))

        self.assertRedirects(
            response,
            reverse("accounts:vendor_application")
        )

    def test_approved_vendor_can_access_seller_dashboard(self):
        self.customer.role = User.Role.STUDENT_VENDOR
        self.customer.save()

        self.client.login(
            username="testcustomer",
            password="TestPass123!"
        )

        response = self.client.get(reverse("marketplace:seller_dashboard"))

        self.assertEqual(response.status_code, 200)


class ListingLifecycleTests(TestCase):

    def setUp(self):
        self.vendor = User.objects.create_user(
            username="testvendor",
            email="vendor@example.com",
            password="TestPass123!",
            role=User.Role.STUDENT_VENDOR
        )

        self.other_vendor = User.objects.create_user(
            username="othervendor",
            email="other@example.com",
            password="TestPass123!",
            role=User.Role.STUDENT_VENDOR
        )

        self.category = Category.objects.create(
            name="Electronics",
            slug="electronics",
            description="Electronic products"
        )

        self.listing = Listing.objects.create(
            vendor=self.vendor,
            category=self.category,
            listing_type=Listing.ListingType.PRODUCT,
            title="Used Laptop",
            description="A laptop in good condition.",
            price=25000,
            location="Kisii",
            status=Listing.Status.PUBLISHED
        )

        self.client.login(
            username="testvendor",
            password="TestPass123!"
        )

    def test_vendor_can_create_listing(self):
        response = self.client.post(
            reverse("marketplace:create_listing"),
            {
                "listing_type": Listing.ListingType.PRODUCT,
                "title": "Samsung Phone",
                "category": self.category.pk,
                "description": "A smartphone in excellent condition.",
                "price": "15000",
                "location": "Kisii",
                "status": Listing.Status.PUBLISHED,
            }
        )

        self.assertRedirects(
            response,
            reverse("marketplace:seller_dashboard")
        )

        created_listing = Listing.objects.get(title="Samsung Phone")

        self.assertEqual(created_listing.vendor, self.vendor)
        self.assertEqual(created_listing.category, self.category)
        self.assertEqual(created_listing.slug, "samsung-phone")
        self.assertEqual(
            created_listing.status,
            Listing.Status.PUBLISHED
        )

    def test_vendor_can_edit_own_listing(self):
        response = self.client.post(
            reverse(
                "marketplace:edit_listing",
                kwargs={"slug": self.listing.slug}
            ),
            {
                "listing_type": Listing.ListingType.PRODUCT,
                "title": "Updated Laptop",
                "category": self.category.pk,
                "description": "Updated laptop description.",
                "price": "30000",
                "location": "Migori",
                "status": Listing.Status.PUBLISHED,
            }
        )

        self.assertRedirects(
            response,
            reverse("marketplace:seller_dashboard")
        )

        self.listing.refresh_from_db()

        self.assertEqual(self.listing.title, "Updated Laptop")
        self.assertEqual(self.listing.description, "Updated laptop description.")
        self.assertEqual(str(self.listing.price), "30000.00")
        self.assertEqual(self.listing.location, "Migori")

    def test_vendor_cannot_edit_another_vendors_listing(self):
        other_listing = Listing.objects.create(
            vendor=self.other_vendor,
            category=self.category,
            listing_type=Listing.ListingType.PRODUCT,
            title="Other Vendor Laptop",
            description="This listing belongs to another vendor.",
            price=20000,
            location="Kisii",
            status=Listing.Status.PUBLISHED
        )

        response = self.client.get(
            reverse(
                "marketplace:edit_listing",
                kwargs={"slug": other_listing.slug}
            )
        )

        self.assertEqual(response.status_code, 404)

        other_listing.refresh_from_db()
        self.assertEqual(other_listing.title, "Other Vendor Laptop")
        self.assertEqual(other_listing.vendor, self.other_vendor)
