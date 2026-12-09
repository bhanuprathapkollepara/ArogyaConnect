"""Tests for the core application views, forms, and services."""

from django.test import TestCase
from django.urls import reverse

from apps.core.models import Country, District, Pincode, State
from apps.core.services import get_or_create_pincode_location


class CoreViewsTests(TestCase):
    """Test class-based views in core."""

    def test_home_page_loads(self):
        response = self.client.get(reverse("core:home"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "core/home.html")

    def test_home_post_redirects_to_signup_with_selected_role(self):
        response = self.client.post(reverse("core:home"), {"role": "doctor"})
        self.assertRedirects(
            response,
            f"{reverse('accounts:signup')}?role=doctor",
            fetch_redirect_response=False,
        )

    def test_home_post_rejects_invalid_role(self):
        response = self.client.post(reverse("core:home"), {"role": "admin"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Please select a valid account type.")

    def test_about_page_loads(self):
        response = self.client.get(reverse("core:about"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "core/about.html")

    def test_contact_page_loads(self):
        response = self.client.get(reverse("core:contact"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "core/contact.html")


class LocationServiceTests(TestCase):
    """Test hierarchical location creation helper."""

    def test_get_or_create_pincode_location_creates_hierarchy(self):
        pincode = get_or_create_pincode_location(
            country_name="United States",
            state_name="California",
            district_name="San Francisco",
            pincode_value="94105",
        )
        self.assertIsNotNone(pincode)
        self.assertTrue(Country.objects.filter(name="United States").exists())
        self.assertTrue(State.objects.filter(name="California", country__name="United States").exists())
        self.assertTrue(District.objects.filter(name="San Francisco", state__name="California").exists())
        self.assertTrue(Pincode.objects.filter(pincode="94105", district__name="San Francisco").exists())
        self.assertEqual(str(pincode), "94105 - San Francisco")
