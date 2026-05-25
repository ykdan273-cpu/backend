from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Booking, UserRole, Workshop

User = get_user_model()


class WorkshopBookingApiTests(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_user(username="admin", password="AdminPass123")
        self.admin.is_staff = True
        self.admin.save(update_fields=["is_staff"])
        self.user = User.objects.create_user(username="user1", password="UserPass123")
        self.workshop = Workshop.objects.create(
            title="Python Basics",
            duration_minutes=90,
            participants_limit=2,
            created_by=self.admin,
        )

    def test_register_user(self):
        response = self.client.post(
            reverse("register"),
            {
                "username": "new_user",
                "password": "1234",
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(User.objects.filter(username="new_user").exists())
        self.assertEqual(response.data["role"], UserRole.ROLE_USER)
        self.assertNotIn("password", response.data)
        self.assertNotIn("password_confirm", response.data)

    def test_api_returns_json_only(self):
        response = self.client.get("/api/workshops/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response["Content-Type"], "application/json")

        html_response = self.client.get("/api/workshops/", HTTP_ACCEPT="text/html")
        self.assertEqual(html_response.status_code, status.HTTP_406_NOT_ACCEPTABLE)

    def test_non_admin_cannot_create_workshop(self):
        self.client.force_authenticate(self.user)
        response = self.client.post(
            "/api/workshops/",
            {
                "title": "Django Advanced",
                "duration_minutes": 120,
                "participants_limit": 10,
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_user_can_create_booking(self):
        self.client.force_authenticate(self.user)
        response = self.client.post(
            "/api/bookings/",
            {"workshop": self.workshop.id},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Booking.objects.filter(user=self.user, workshop=self.workshop).count(), 1)
        self.assertEqual(UserRole.objects.get(user=self.user).role, UserRole.ROLE_USER)

    def test_user_cannot_book_twice(self):
        Booking.objects.create(user=self.user, workshop=self.workshop)
        self.client.force_authenticate(self.user)
        response = self.client.post(
            "/api/bookings/",
            {"workshop": self.workshop.id},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_admin_gets_admin_role(self):
        self.assertEqual(UserRole.objects.get(user=self.admin).role, UserRole.ROLE_ADMIN)
