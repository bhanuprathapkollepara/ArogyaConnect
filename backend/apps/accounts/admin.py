"""Django admin configuration for accounts models."""

from django.contrib import admin

from apps.accounts.models import AccountProfile


@admin.register(AccountProfile)
class AccountProfileAdmin(admin.ModelAdmin):
    """Admin view for AccountProfile."""

    list_display = ("user", "role", "location")
    list_filter = ("role",)
    list_select_related = ("user", "location", "location__district", "location__district__state")
    search_fields = ("user__username", "user__email", "location__pincode")
