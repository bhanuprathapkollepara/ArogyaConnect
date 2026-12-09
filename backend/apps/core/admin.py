"""Django admin configuration for core location models."""

from django.contrib import admin

from apps.core.models import Country, District, Pincode, State


@admin.register(Country)
class CountryAdmin(admin.ModelAdmin):
    """Admin view for Country."""

    list_display = ("name", "created_at", "updated_at")
    search_fields = ("name",)
    ordering = ("name",)


@admin.register(State)
class StateAdmin(admin.ModelAdmin):
    """Admin view for State."""

    list_display = ("name", "country", "created_at", "updated_at")
    list_filter = ("country",)
    list_select_related = ("country",)
    search_fields = ("name", "country__name")
    ordering = ("country__name", "name")


@admin.register(District)
class DistrictAdmin(admin.ModelAdmin):
    """Admin view for District."""

    list_display = ("name", "state", "created_at", "updated_at")
    list_filter = ("state__country", "state")
    list_select_related = ("state", "state__country")
    search_fields = ("name", "state__name")
    ordering = ("state__country__name", "state__name", "name")


@admin.register(Pincode)
class PincodeAdmin(admin.ModelAdmin):
    """Admin view for Pincode."""

    list_display = ("pincode", "district", "created_at", "updated_at")
    list_filter = ("district__state__country", "district__state", "district")
    list_select_related = ("district", "district__state", "district__state__country")
    search_fields = ("pincode", "district__name")
    ordering = ("pincode",)
