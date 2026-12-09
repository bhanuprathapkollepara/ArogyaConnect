"""Tests for account registration, authentication, logout, and dashboard CBVs."""

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse

from apps.accounts.models import AccountProfile, MedicalReport
from apps.core.models import Country, District, Pincode, State


class AccountsViewsTests(TestCase):
    """Integration tests for accounts views and services."""

    def setUp(self):
        self.country, _ = Country.objects.get_or_create(name="India")
        self.state, _ = State.objects.get_or_create(country=self.country, name="Karnataka")
        self.district, _ = District.objects.get_or_create(state=self.state, name="Bengaluru Urban")
        self.pincode, _ = Pincode.objects.get_or_create(district=self.district, pincode="560001")

    def _valid_signup_payload(self, **overrides):
        payload = {
            "role": "doctor",
            "first_name": "Asha",
            "middle_name": "Devi",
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
        self.assertEqual(user.first_name, "Asha")
        self.assertEqual(profile.middle_name, "Devi")
        self.assertEqual(user.last_name, "Rao")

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
        self.assertEqual(dashboard_response.context["full_name"], "Ravi Kumar")

        logout_response = self.client.post(reverse("accounts:logout"))
        self.assertRedirects(logout_response, reverse("core:home"))

    def test_dashboard_requires_authentication(self):
        response = self.client.get(reverse("accounts:dashboard"))
        self.assertRedirects(
            response,
            f"{reverse('accounts:login')}?next={reverse('accounts:dashboard')}",
        )

    def test_signup_state_dropdown_contains_all_india_states(self):
        response = self.client.get(reverse("accounts:signup"), {"role": "doctor"})
        self.assertEqual(response.status_code, 200)

        india_state_names = set(
            State.objects.filter(country__name="India").values_list("name", flat=True)
        )
        context_state_names = {state.name for state in response.context["states"]}
        self.assertTrue(india_state_names.issubset(context_state_names))

    def test_patient_report_upload_and_storage(self):
        user_model = get_user_model()
        user = user_model.objects.create_user(
            username="patient_two",
            email="patient2@example.com",
            password="StrongPassword!2026",
            first_name="Sita",
            last_name="Devi",
        )
        profile = AccountProfile.objects.create(user=user, role="patient", location=self.pincode)

        self.client.force_login(user)
        response = self.client.post(
            reverse("accounts:dashboard"),
            {
                "action": "medical_report",
                "title": "Blood Test",
                "report_file": SimpleUploadedFile("report.pdf", b"fake_pdf_data", content_type="application/pdf"),
            },
        )

        self.assertRedirects(response, reverse("accounts:dashboard"))
        report = MedicalReport.objects.get(patient_profile=profile)
        self.assertTrue(report.report_file.name.startswith("documents/patients/medical_reports/"))

    def test_patient_can_upload_medical_report(self):
        user_model = get_user_model()
        user = user_model.objects.create_user(
            username="patient_upload",
            email="patient.upload@example.com",
            password="StrongPassword!2026",
        )
        profile = AccountProfile.objects.create(user=user, role="patient", location=self.pincode)

        self.client.force_login(user)
        response = self.client.post(
            reverse("accounts:dashboard"),
            {
                "action": "medical_report",
                "title": "Blood Test",
                "report_file": SimpleUploadedFile("blood-test.pdf", b"pdf-content", content_type="application/pdf"),
            },
        )

        self.assertRedirects(response, reverse("accounts:dashboard"))
        report = MedicalReport.objects.get(patient_profile=profile)
        self.assertTrue(report.report_file.name.startswith("documents/patients/medical_reports/"))

    def test_profile_image_upload_paths_follow_role(self):
        patient = AccountProfile(role="patient")
        doctor = AccountProfile(role="doctor")

        self.assertTrue(patient.profile_image.field.generate_filename(patient, "avatar.png").startswith("images/patients/"))
        self.assertTrue(doctor.profile_image.field.generate_filename(doctor, "avatar.png").startswith("images/doctors/"))
