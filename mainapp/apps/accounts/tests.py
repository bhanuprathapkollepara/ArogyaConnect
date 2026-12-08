"""Tests for account registration, authentication, logout, and dashboard CBVs."""

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from apps.accounts.models import AccountProfile
from apps.core.models import Country, District, Pincode, State


class AccountsViewsTests(TestCase):
    """Integration tests for accounts views and services."""

    def setUp(self):
        self.country = Country.objects.create(name="India")
        self.state = State.objects.create(country=self.country, name="Karnataka")
        self.district = District.objects.create(state=self.state, name="Bengaluru Urban")
        self.pincode = Pincode.objects.create(district=self.district, pincode="560001")

    def _valid_signup_payload(self, **overrides):
        payload = {
            "role": "doctor",
            "first_name": "Asha",
            "middle_name": "",
            "last_name": "Rao",
            "date_of_birth": "1992-05-14",
            "gender": "female",
            "email": "asha.rao@example.com",
            "mobile_number": "9876543210",
            "country": "India",
            "state": "Karnataka",
            "district": "Bengaluru Urban",
            "pincode": "560001",
            "username": "asha_rao",
            "password": "StrongPassword!2026",
            "confirm_password": "StrongPassword!2026",
            "terms": "on",
            "privacy": "on",
        }
        payload.update(overrides)
        return payload

    def test_signup_page_loads_with_role(self):
        response = self.client.get(reverse("accounts:signup"), {"role": "doctor"})
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "accounts/signup.html")
        self.assertEqual(response.context["role"], "doctor")

    def test_signup_creates_user_and_profile_and_redirects_to_dashboard(self):
        response = self.client.post(reverse("accounts:signup"), self._valid_signup_payload())
        self.assertRedirects(response, reverse("accounts:dashboard"))

        user_model = get_user_model()
        user = user_model.objects.get(username="asha_rao")
        profile = AccountProfile.objects.get(user=user)
        self.assertEqual(profile.role, "doctor")
        self.assertEqual(profile.location, self.pincode)

    def test_signup_rejects_mismatched_passwords(self):
        response = self.client.post(
            reverse("accounts:signup"),
            self._valid_signup_payload(confirm_password="DifferentPassword!2026"),
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Passwords do not match.")
        self.assertEqual(get_user_model().objects.count(), 0)

    def test_login_and_dashboard_and_logout_flow(self):
        user_model = get_user_model()
        user = user_model.objects.create_user(
            username="patient_one",
            email="patient1@example.com",
            password="StrongPassword!2026",
            first_name="Ravi",
            last_name="Kumar",
        )
        AccountProfile.objects.create(user=user, role="patient", location=self.pincode)

        login_response = self.client.post(
            reverse("accounts:login"),
            {
                "role": "patient",
                "email": "patient1@example.com",
                "password": "StrongPassword!2026",
            },
        )
        self.assertRedirects(login_response, reverse("accounts:dashboard"))

        dashboard_response = self.client.get(reverse("accounts:dashboard"))
        self.assertEqual(dashboard_response.status_code, 200)
        self.assertEqual(dashboard_response.context["role"], "patient")
        self.assertEqual(dashboard_response.context["location"], self.pincode)

        logout_response = self.client.post(reverse("accounts:logout"))
        self.assertRedirects(logout_response, reverse("core:home"))

    def test_dashboard_requires_authentication(self):
        response = self.client.get(reverse("accounts:dashboard"))
        self.assertRedirects(
            response,
            f"{reverse('accounts:login')}?next={reverse('accounts:dashboard')}",
        )
