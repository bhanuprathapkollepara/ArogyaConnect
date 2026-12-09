"""Location query and persistence services for the core application."""

import json

from apps.core.models import Country, District, Pincode, State


def get_location_context() -> dict:
    """Build location dropdown querysets and serialized JSON options for templates."""
    core_locations = Pincode.objects.filter(district__isnull=False).select_related(
        "district__state__country"
    )
    countries = Country.objects.values_list("name", flat=True).distinct().order_by("name")
    states = State.objects.select_related("country").order_by("country__name", "name")
    districts = District.objects.select_related("state__country").order_by(
        "state__country__name",
        "state__name",
        "name",
    )
    pincodes = (
        Pincode.objects.filter(district__isnull=False)
        .values_list("pincode", flat=True)
        .distinct()
        .order_by("pincode")
    )
    location_options = list(
        Pincode.objects.filter(district__isnull=False)
        .select_related("district__state__country")
        .values(
            "pincode",
            "district__name",
            "district__state__name",
            "district__state__country__name",
        )
        .distinct()
        .order_by(
            "district__state__country__name",
            "district__state__name",
            "district__name",
            "pincode",
        )
    )
    return {
        "core_locations": core_locations,
        "countries": countries,
        "states": states,
        "districts": districts,
        "pincodes": pincodes,
        "location_options_json": json.dumps(location_options),
        "locations": core_locations,
    }


def get_or_create_pincode_location(
    *,
    country_name: str,
    state_name: str = "",
    district_name: str = "",
    pincode_value: str = "",
) -> Pincode | None:
    """Resolve or create hierarchical Country/State/District/Pincode records."""
    country_name = country_name.strip()
    state_name = state_name.strip()
    district_name = district_name.strip()
    pincode_value = pincode_value.strip()

    if not country_name:
        return None

    country, _ = Country.objects.get_or_create(name=country_name)
    if not state_name:
        return None

    state, _ = State.objects.get_or_create(country=country, name=state_name)
    if not district_name:
        return None

    district, _ = District.objects.get_or_create(state=state, name=district_name)
    if not pincode_value:
        return None

    location, _ = Pincode.objects.get_or_create(district=district, pincode=pincode_value)
    return location
