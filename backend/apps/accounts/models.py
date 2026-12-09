"""User profile models for the accounts application."""

from django.conf import settings
from django.db import models

from apps.core.constants import AccountRole, DEFAULT_ROLE
from apps.core.models import Pincode


def profile_image_upload_to(instance, filename: str) -> str:
    """Store profile images in role-specific media folders."""
    if instance.role == "doctor":
        return f"images/doctors/{filename}"
    if instance.role == "patient":
        return f"images/patients/{filename}"
    return f"images/users/{filename}"


class AccountProfile(models.Model):
    """Extended profile storing user role and location."""

    ROLE_CHOICES = AccountRole.choices

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="account_profile",
    )
    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default=DEFAULT_ROLE,
    )
    location = models.ForeignKey(
        Pincode,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="account_profiles",
    )
    middle_name = models.CharField(max_length=150, blank=True, default="")
    profile_image = models.ImageField(
        upload_to=profile_image_upload_to,
        blank=True,
        null=True,
    )

    def __str__(self) -> str:
        return f"{self.user.get_username()} ({self.get_role_display()})"


class MedicalReport(models.Model):
    """Medical document uploaded by a patient."""

    patient_profile = models.ForeignKey(
        "AccountProfile",
        on_delete=models.CASCADE,
        related_name="medical_reports",
    )
    title = models.CharField(max_length=150, blank=True)
    report_file = models.FileField(upload_to="documents/patients/medical_reports/")
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-uploaded_at",)

    def __str__(self) -> str:
        return self.title or self.report_file.name
