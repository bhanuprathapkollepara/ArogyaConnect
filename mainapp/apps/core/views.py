"""Class-based views for the core application."""

from urllib.parse import urlencode

from django.urls import reverse
from django.views.generic import FormView, TemplateView

from apps.core.constants import ALLOWED_ROLES, DEFAULT_ROLE
from apps.core.forms import RoleSelectionForm


class HomeView(FormView):
    """Landing page allowing users to select an account role before signup."""

    template_name = "core/home.html"
    form_class = RoleSelectionForm

    def get_initial(self) -> dict:
        """Pre-select role if provided via query parameters."""
        initial = super().get_initial()
        role = self.request.GET.get("role", DEFAULT_ROLE)
        initial["role"] = role if role in ALLOWED_ROLES else DEFAULT_ROLE
        return initial

    def form_valid(self, form):
        """Store validated role for redirect URL generation."""
        self.selected_role = form.cleaned_data["role"]
        return super().form_valid(form)

    def get_success_url(self) -> str:
        """Redirect to signup with the chosen role query parameter."""
        query = urlencode({"role": getattr(self, "selected_role", DEFAULT_ROLE)})
        return f"{reverse('accounts:signup')}?{query}"


class AboutView(TemplateView):
    """Static informational page describing ArogyaConnect."""

    template_name = "core/about.html"


class ContactView(TemplateView):
    """Contact and support information page."""

    template_name = "core/contact.html"
