
from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse

from .models import Notification

User = get_user_model()


class NotificationWorkflowTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            email="testuser@example.com",
            password="TestPass123!"
        )

        self.other_user = User.objects.create_user(
            username="otheruser",
            email="other@example.com",
            password="TestPass123!"
        )

        self.notification = Notification.objects.create(
            recipient=self.user,
            notification_type=Notification.Type.ENQUIRY,
            title="New Customer Enquiry",
            message="A customer sent you an enquiry.",
            link="/enquiries/seller/"
        )

        self.second_notification = Notification.objects.create(
            recipient=self.user,
            notification_type=Notification.Type.SYSTEM,
            title="System Update",
            message="Your account has been updated."
        )

        self.other_notification = Notification.objects.create(
            recipient=self.other_user,
            notification_type=Notification.Type.ENQUIRY,
            title="Private Notification",
            message="This belongs to another user."
        )

    def test_authenticated_user_can_view_notifications(self):
        self.client.login(
            username="testuser",
            password="TestPass123!"
        )

        response = self.client.get(
            reverse("notifications:notification_list")
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "New Customer Enquiry")
        self.assertContains(response, "System Update")

    def test_user_cannot_view_another_users_notifications(self):
        self.client.login(
            username="testuser",
            password="TestPass123!"
        )

        response = self.client.get(
            reverse("notifications:notification_list")
        )

        self.assertNotContains(response, "Private Notification")

    def test_notification_counts_are_correct(self):
        self.second_notification.is_read = True
        self.second_notification.save()

        self.client.login(
            username="testuser",
            password="TestPass123!"
        )

        response = self.client.get(
            reverse("notifications:notification_list")
        )

        self.assertEqual(response.context["total_count"], 2)
        self.assertEqual(response.context["unread_count"], 1)
        self.assertEqual(response.context["read_count"], 1)

    def test_user_can_mark_notification_as_read(self):
        self.user.role = User.Role.STUDENT_VENDOR
        self.user.save()

        self.client.login(
            username="testuser",
            password="TestPass123!"
        )

        response = self.client.post(
            reverse(
                "notifications:mark_as_read",
                kwargs={"notification_id": self.notification.pk}
            )
        )

        self.assertRedirects(
            response,
            "/enquiries/seller/",
            fetch_redirect_response=False
        )

        self.notification.refresh_from_db()
        self.assertTrue(self.notification.is_read)

    def test_user_cannot_mark_another_users_notification_as_read(self):
        self.client.login(
            username="testuser",
            password="TestPass123!"
        )

        response = self.client.post(
            reverse(
                "notifications:mark_as_read",
                kwargs={"notification_id": self.other_notification.pk}
            )
        )

        self.assertEqual(response.status_code, 404)

        self.other_notification.refresh_from_db()
        self.assertFalse(self.other_notification.is_read)

    def test_mark_as_read_requires_post(self):
        self.client.login(
            username="testuser",
            password="TestPass123!"
        )

        response = self.client.get(
            reverse(
                "notifications:mark_as_read",
                kwargs={"notification_id": self.notification.pk}
            )
        )

        self.assertEqual(response.status_code, 405)

        self.notification.refresh_from_db()
        self.assertFalse(self.notification.is_read)

    def test_user_can_mark_all_notifications_as_read(self):
        self.client.login(
            username="testuser",
            password="TestPass123!"
        )

        response = self.client.post(
            reverse("notifications:mark_all_as_read")
        )

        self.assertRedirects(
            response,
            reverse("notifications:notification_list")
        )

        self.notification.refresh_from_db()
        self.second_notification.refresh_from_db()

        self.assertTrue(self.notification.is_read)
        self.assertTrue(self.second_notification.is_read)

    def test_mark_all_does_not_affect_other_users(self):
        self.client.login(
            username="testuser",
            password="TestPass123!"
        )

        self.client.post(
            reverse("notifications:mark_all_as_read")
        )

        self.other_notification.refresh_from_db()
        self.assertFalse(self.other_notification.is_read)

    def test_notification_count_context_processor(self):
        self.client.login(
            username="testuser",
            password="TestPass123!"
        )

        response = self.client.get(
            reverse("notifications:notification_list")
        )

        self.assertEqual(
            response.context["unread_notification_count"],
            2
        )

    def test_notification_count_excludes_other_users(self):
        self.client.login(
            username="testuser",
            password="TestPass123!"
        )

        response = self.client.get(
            reverse("notifications:notification_list")
        )

        self.assertEqual(
            response.context["unread_notification_count"],
            2
        )

    def test_anonymous_user_cannot_access_notification_centre(self):
        response = self.client.get(
            reverse("notifications:notification_list")
        )

        self.assertRedirects(
            response,
            f"{reverse('accounts:login')}?next="
            f"{reverse('notifications:notification_list')}"
        )

    def test_anonymous_user_cannot_mark_notification_as_read(self):
        response = self.client.post(
            reverse(
                "notifications:mark_as_read",
                kwargs={"notification_id": self.notification.pk}
            )
        )

        expected_url = (
            f"{reverse('accounts:login')}?next="
            f"{reverse('notifications:mark_as_read', kwargs={'notification_id': self.notification.pk})}"
        )

        self.assertRedirects(response, expected_url)

    def test_anonymous_user_cannot_mark_all_as_read(self):
        response = self.client.post(
            reverse("notifications:mark_all_as_read")
        )

        self.assertRedirects(
            response,
            f"{reverse('accounts:login')}?next="
            f"{reverse('notifications:mark_all_as_read')}"
        )

        self.notification.refresh_from_db()
        self.assertFalse(self.notification.is_read)

    def test_external_notification_redirect_is_rejected(self):
        self.notification.link = "https://example.com"
        self.notification.save()

        self.client.login(
            username="testuser",
            password="TestPass123!"
        )

        response = self.client.post(
            reverse(
                "notifications:mark_as_read",
                kwargs={"notification_id": self.notification.pk}
            )
        )

        self.assertRedirects(
            response,
            reverse("notifications:notification_list")
        )

        self.notification.refresh_from_db()
        self.assertTrue(self.notification.is_read)

    def test_mark_all_requires_post(self):
        self.client.login(
            username="testuser",
            password="TestPass123!"
        )

        response = self.client.get(
            reverse("notifications:mark_all_as_read")
        )

        self.assertEqual(response.status_code, 405)

        self.notification.refresh_from_db()
        self.assertFalse(self.notification.is_read)
