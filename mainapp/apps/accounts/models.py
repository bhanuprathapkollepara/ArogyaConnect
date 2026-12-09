"""User profile models for the accounts application."""

from django.conf import settings
from django.db import models

from apps.core.constants import AccountRole, DEFAULT_ROLE
from apps.core.models import Pincode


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

    def __str__(self) -> str:
        return f"{self.user.get_username()} ({self.get_role_display()})"
