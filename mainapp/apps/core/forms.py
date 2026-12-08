"""Forms for the core application."""

from django import forms

from apps.core.constants import AccountRole, DEFAULT_ROLE


class RoleSelectionForm(forms.Form):
    """Validate account role chosen on the landing page."""

    role = forms.ChoiceField(
        choices=AccountRole.choices,
        initial=DEFAULT_ROLE,
        error_messages={"invalid_choice": "Please select a valid account type."},
    )
