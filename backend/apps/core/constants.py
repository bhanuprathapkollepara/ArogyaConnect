"""Shared constants for the ArogyaConnect platform."""

from django.db import models


class AccountRole(models.TextChoices):
    """Supported account roles across the platform."""

    PATIENT = "patient", "Patient"
    DOCTOR = "doctor", "Doctor"
    HOSPITAL = "hospital", "Hospital"


DEFAULT_ROLE = AccountRole.PATIENT
ALLOWED_ROLES = frozenset(AccountRole.values)
