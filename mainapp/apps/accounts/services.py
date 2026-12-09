"""Business logic services for account registration and session state."""

from django.contrib.auth import get_user_model, login
from django.db import transaction

from apps.accounts.models import AccountProfile
from apps.core.constants import DEFAULT_ROLE
from apps.core.services import get_or_create_pincode_location


def sync_account_session(request, user, fallback_role: str = DEFAULT_ROLE) -> AccountProfile | None:
    """Persist the user's active role and location ID into the session."""
    profile = (
        AccountProfile.objects.select_related("location__district__state__country")
        .filter(user=user)
        .first()
    )
    if profile:
        request.session["role"] = profile.role
        request.session["location_id"] = profile.location_id
    else:
        request.session["role"] = fallback_role
        request.session["location_id"] = None
    return profile


@transaction.atomic
def register_user_account(request, cleaned_data: dict):
    """Create a User, associated AccountProfile, and log the user in."""
    user_model = get_user_model()
    location = get_or_create_pincode_location(
        country_name=cleaned_data.get("country", ""),
        state_name=cleaned_data.get("state", ""),
        district_name=cleaned_data.get("district", ""),
        pincode_value=cleaned_data.get("pincode", ""),
    )

    user = user_model.objects.create_user(
        username=cleaned_data["username"],
        email=cleaned_data["email"],
        password=cleaned_data["password"],
        first_name=cleaned_data["first_name"],
        last_name=cleaned_data["last_name"],
    )
    role = cleaned_data.get("role") or DEFAULT_ROLE
    profile = AccountProfile.objects.create(
        user=user,
        role=role,
        location=location,
        middle_name=cleaned_data.get("middle_name", ""),
    )

    login(request, user)
    request.session["role"] = role
    request.session["location_id"] = location.id if location else None
    return user, profile
