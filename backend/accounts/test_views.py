from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


User = get_user_model()


class AuthenticationViewTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(
            username="test_player",
            password="ArenaTestPassword123!",
        )

    def test_registration_page_loads(self):
        response = self.client.get(
            reverse("accounts:register")
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response,
            "accounts/register.html",
        )

    def test_user_can_register(self):
        response = self.client.post(
            reverse("accounts:register"),
            {
                "username": "new_player",
                "password1": "NewArenaPassword123!",
                "password2": "NewArenaPassword123!",
            },
        )

        self.assertRedirects(
            response,
            reverse("accounts:login"),
        )

        self.assertTrue(
            User.objects.filter(
                username="new_player"
            ).exists()
        )

    def test_duplicate_username_is_rejected(self):
        response = self.client.post(
            reverse("accounts:register"),
            {
                "username": "test_player",
                "password1": "NewArenaPassword123!",
                "password2": "NewArenaPassword123!",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["form"].errors)

        self.assertEqual(
            User.objects.filter(
                username="test_player"
            ).count(),
            1,
        )

    def test_mismatched_passwords_are_rejected(self):
        response = self.client.post(
            reverse("accounts:register"),
            {
                "username": "another_player",
                "password1": "NewArenaPassword123!",
                "password2": "DifferentPassword123!",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["form"].errors)

        self.assertFalse(
            User.objects.filter(
                username="another_player"
            ).exists()
        )

    def test_login_page_loads(self):
        response = self.client.get(
            reverse("accounts:login")
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response,
            "accounts/login.html",
        )

    def test_user_can_log_in(self):
        response = self.client.post(
            reverse("accounts:login"),
            {
                "username": "test_player",
                "password": "ArenaTestPassword123!",
            },
        )

        self.assertRedirects(
            response,
            reverse("facilities:list"),
        )

        self.assertIn(
            "_auth_user_id",
            self.client.session,
        )

    def test_invalid_password_is_rejected(self):
        response = self.client.post(
            reverse("accounts:login"),
            {
                "username": "test_player",
                "password": "incorrect_password",
            },
        )

        self.assertEqual(response.status_code, 200)

        self.assertNotIn(
            "_auth_user_id",
            self.client.session,
        )

    def test_user_can_log_out(self):
        self.client.force_login(self.user)

        response = self.client.post(
            reverse("accounts:logout")
        )

        self.assertRedirects(
            response,
            reverse("home"),
        )

        self.assertNotIn(
            "_auth_user_id",
            self.client.session,
        )

    def test_logout_rejects_get_request(self):
        self.client.force_login(self.user)

        response = self.client.get(
            reverse("accounts:logout")
        )

        self.assertEqual(response.status_code, 405)

        self.assertIn(
            "_auth_user_id",
            self.client.session,
        )