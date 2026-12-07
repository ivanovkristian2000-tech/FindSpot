from apps.users.models import User

from .base import BaseAPITestCase


class UserAPITests(BaseAPITestCase):

    def test_registration(self):
        response = self.client.post(
            "/api/auth/register/",
            {
                "email": "new@test.example",
                "first_name": "New",
                "last_name": "User",
                "password": self.password,
                "role": "Renter",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 201)

        user = User.objects.get(email="new@test.example")

        self.assertTrue(user.check_password(self.password))
        self.assertTrue(
            user.groups.filter(name="Renter").exists()
        )
        self.assertNotIn("password", response.data)

    def test_duplicate_email(self):
        response = self.client.post(
            "/api/auth/register/",
            {
                "email": self.renter.email,
                "first_name": "Test",
                "last_name": "User",
                "password": self.password,
                "role": "Renter",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 400)

    def test_invalid_password(self):
        response = self.client.post(
            "/api/auth/login/",
            {
                "email": self.renter.email,
                "password": "WrongPassword",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 401)

    def test_jwt_lifecycle(self):
        response = self.client.post(
            "/api/auth/login/",
            {
                "email": self.renter.email,
                "password": self.password,
            },
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

        access = response.data["access"]
        refresh = response.data["refresh"]

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {access}"
        )

        response = self.client.get("/api/reservations/")
        self.assertEqual(response.status_code, 200)

        self.client.credentials()

        response = self.client.post(
            "/api/auth/refresh/",
            {"refresh": refresh},
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

        new_refresh = response.data["refresh"]

        response = self.client.post(
            "/api/auth/refresh/",
            {"refresh": refresh},
            format="json",
        )

        self.assertEqual(response.status_code, 401)

        response = self.client.post(
            "/api/auth/logout/",
            {"refresh": new_refresh},
            format="json",
        )

        self.assertEqual(response.status_code, 204)

        response = self.client.post(
            "/api/auth/refresh/",
            {"refresh": new_refresh},
            format="json",
        )

        self.assertEqual(response.status_code, 401)
