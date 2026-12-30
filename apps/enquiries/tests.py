
from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse

from apps.marketplace.models import Category, Listing
from apps.notifications.models import Notification

from .models import Enquiry

User = get_user_model()


class EnquiryWorkflowTests(TestCase):

    def setUp(self):
        self.customer = User.objects.create_user(
            username="customer",
            email="customer@example.com",
            password="TestPass123!"
        )

        self.vendor = User.objects.create_user(
            username="vendor",
            email="vendor@example.com",
            password="TestPass123!",
            role=User.Role.STUDENT_VENDOR
        )

        self.other_vendor = User.objects.create_user(
            username="other_vendor",
            email="other@example.com",
            password="TestPass123!",
            role=User.Role.STUDENT_VENDOR
        )

        self.category = Category.objects.create(
            name="Electronics",
            slug="electronics"
        )

        self.listing = Listing.objects.create(
            vendor=self.vendor,
            category=self.category,
            listing_type=Listing.ListingType.PRODUCT,
            title="Laptop",
            description="A good laptop.",
            price=25000,
            location="Kisii",
            status=Listing.Status.PUBLISHED
        )

        self.enquiry = Enquiry.objects.create(
            listing=self.listing,
            sender=self.customer,
            message="Is this laptop still available?"
        )

    def test_customer_can_send_enquiry(self):
        self.client.login(
            username="customer",
            password="TestPass123!"
        )

        response = self.client.post(
            reverse(
                "enquiries:send_enquiry",
                kwargs={"slug": self.listing.slug}
            ),
            {
                "message": "I am interested in purchasing this laptop."
            }
        )

        self.assertRedirects(
            response,
            reverse("enquiries:my_enquiries")
        )

        enquiry = Enquiry.objects.get(
            message="I am interested in purchasing this laptop."
        )

        self.assertEqual(enquiry.sender, self.customer)
        self.assertEqual(enquiry.listing, self.listing)
        self.assertEqual(enquiry.status, Enquiry.Status.NEW)

    def test_sending_enquiry_creates_vendor_notification(self):
        self.client.login(
            username="customer",
            password="TestPass123!"
        )

        self.client.post(
            reverse(
                "enquiries:send_enquiry",
                kwargs={"slug": self.listing.slug}
            ),
            {"message": "Please provide more details."}
        )

        notification = Notification.objects.get(
            recipient=self.vendor,
            notification_type=Notification.Type.ENQUIRY
        )

        self.assertEqual(notification.title, "New Customer Enquiry")
        self.assertFalse(notification.is_read)

    def test_customer_cannot_enquire_about_own_listing(self):
        self.listing.vendor = self.customer
        self.listing.save()

        self.client.login(
            username="customer",
            password="TestPass123!"
        )

        response = self.client.post(
            reverse(
                "enquiries:send_enquiry",
                kwargs={"slug": self.listing.slug}
            ),
            {"message": "I want to enquire about my listing."}
        )

        self.assertRedirects(
            response,
            reverse(
                "marketplace:listing_detail",
                kwargs={"slug": self.listing.slug}
            )
        )

        self.assertFalse(
            Enquiry.objects.filter(
                message="I want to enquire about my listing."
            ).exists()
        )

    def test_customer_cannot_enquire_about_unpublished_listing(self):
        self.listing.status = Listing.Status.DRAFT
        self.listing.save()

        self.client.login(
            username="customer",
            password="TestPass123!"
        )

        response = self.client.post(
            reverse(
                "enquiries:send_enquiry",
                kwargs={"slug": self.listing.slug}
            ),
            {"message": "Is this available?"}
        )

        self.assertEqual(response.status_code, 404)

    def test_vendor_can_view_own_enquiries(self):
        self.client.login(
            username="vendor",
            password="TestPass123!"
        )

        response = self.client.get(
            reverse("enquiries:seller_enquiries")
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.enquiry.message)

    def test_customer_can_view_own_enquiries(self):
        self.client.login(
            username="customer",
            password="TestPass123!"
        )

        response = self.client.get(
            reverse("enquiries:my_enquiries")
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.enquiry.message)

    def test_vendor_can_reply_to_enquiry(self):
        self.client.login(
            username="vendor",
            password="TestPass123!"
        )

        response = self.client.post(
            reverse(
                "enquiries:reply_enquiry",
                kwargs={"enquiry_id": self.enquiry.pk}
            ),
            {
                "seller_reply": "Yes, the laptop is still available."
            }
        )

        self.assertRedirects(
            response,
            reverse("enquiries:seller_enquiries")
        )

        self.enquiry.refresh_from_db()

        self.assertEqual(
            self.enquiry.seller_reply,
            "Yes, the laptop is still available."
        )

        self.assertEqual(
            self.enquiry.status,
            Enquiry.Status.RESPONDED
        )

        self.assertIsNotNone(self.enquiry.replied_at)

    def test_vendor_reply_creates_customer_notification(self):
        self.client.login(
            username="vendor",
            password="TestPass123!"
        )

        self.client.post(
            reverse(
                "enquiries:reply_enquiry",
                kwargs={"enquiry_id": self.enquiry.pk}
            ),
            {
                "seller_reply": "Yes, it is available."
            }
        )

        notification = Notification.objects.get(
            recipient=self.customer,
            notification_type=Notification.Type.REPLY
        )

        self.assertEqual(
            notification.title,
            "Vendor Responded to Your Enquiry"
        )

    def test_vendor_can_close_enquiry(self):
        self.client.login(
            username="vendor",
            password="TestPass123!"
        )

        response = self.client.post(
            reverse(
                "enquiries:close_enquiry",
                kwargs={"enquiry_id": self.enquiry.pk}
            )
        )

        self.assertRedirects(
            response,
            reverse("enquiries:seller_enquiries")
        )

        self.enquiry.refresh_from_db()

        self.assertEqual(
            self.enquiry.status,
            Enquiry.Status.CLOSED
        )

    def test_closing_enquiry_creates_customer_notification(self):
        self.client.login(
            username="vendor",
            password="TestPass123!"
        )

        self.client.post(
            reverse(
                "enquiries:close_enquiry",
                kwargs={"enquiry_id": self.enquiry.pk}
            )
        )

        notification = Notification.objects.get(
            recipient=self.customer,
            notification_type=Notification.Type.SYSTEM
        )

        self.assertEqual(notification.title, "Enquiry Closed")

    def test_vendor_cannot_reply_to_another_vendors_enquiry(self):
        self.enquiry.listing.vendor = self.other_vendor
        self.enquiry.listing.save()

        self.client.login(
            username="vendor",
            password="TestPass123!"
        )

        response = self.client.post(
            reverse(
                "enquiries:reply_enquiry",
                kwargs={"enquiry_id": self.enquiry.pk}
            ),
            {"seller_reply": "Unauthorized reply."}
        )

        self.assertEqual(response.status_code, 404)

        self.enquiry.refresh_from_db()

        self.assertEqual(self.enquiry.seller_reply, "")
        self.assertEqual(self.enquiry.status, Enquiry.Status.NEW)

    def test_vendor_cannot_close_another_vendors_enquiry(self):
        self.enquiry.listing.vendor = self.other_vendor
        self.enquiry.listing.save()

        self.client.login(
            username="vendor",
            password="TestPass123!"
        )

        response = self.client.post(
            reverse(
                "enquiries:close_enquiry",
                kwargs={"enquiry_id": self.enquiry.pk}
            )
        )

        self.assertEqual(response.status_code, 404)

        self.enquiry.refresh_from_db()

        self.assertEqual(self.enquiry.status, Enquiry.Status.NEW)

    def test_closed_enquiry_cannot_receive_reply(self):
        self.enquiry.status = Enquiry.Status.CLOSED
        self.enquiry.save()

        self.client.login(
            username="vendor",
            password="TestPass123!"
        )

        response = self.client.post(
            reverse(
                "enquiries:reply_enquiry",
                kwargs={"enquiry_id": self.enquiry.pk}
            ),
            {"seller_reply": "This should not be accepted."}
        )

        self.assertRedirects(
            response,
            reverse("enquiries:seller_enquiries")
        )

        self.enquiry.refresh_from_db()

        self.assertEqual(self.enquiry.seller_reply, "")
        self.assertEqual(self.enquiry.status, Enquiry.Status.CLOSED)

    def test_customer_cannot_access_seller_enquiries(self):
        self.client.login(
            username="customer",
            password="TestPass123!"
        )

        response = self.client.get(
            reverse("enquiries:seller_enquiries")
        )

        self.assertRedirects(
            response,
            reverse("accounts:vendor_application")
        )

    def test_anonymous_user_cannot_access_customer_enquiries(self):
        response = self.client.get(
            reverse("enquiries:my_enquiries")
        )

        self.assertRedirects(
            response,
            f"{reverse('accounts:login')}?next="
            f"{reverse('enquiries:my_enquiries')}"
        )
