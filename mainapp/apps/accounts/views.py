"""Class-based views for user authentication and workspace dashboard."""

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView as AuthLoginView
from django.contrib.auth.views import LogoutView as AuthLogoutView
from django.urls import reverse_lazy
from django.views.generic import FormView, TemplateView

from apps.accounts.forms import EmailLoginForm, SignupForm
from apps.accounts.models import AccountProfile
from apps.accounts.services import register_user_account, sync_account_session
from apps.core.constants import DEFAULT_ROLE
from apps.core.mixins import RoleContextMixin
from apps.core.models import Pincode
from apps.core.services import get_location_context


class SignupView(RoleContextMixin, FormView):
    """Handle role-based account registration."""

    template_name = "accounts/signup.html"
    form_class = SignupForm
    success_url = reverse_lazy("accounts:dashboard")

    def get_initial(self) -> dict:
        """Initialize form with validated role from request."""
        initial = super().get_initial()
        initial["role"] = self.get_role()
        return initial

    def get_context_data(self, **kwargs) -> dict:
        """Include role and hierarchical location options in template context."""
        context = super().get_context_data(**kwargs)
        context.update(get_location_context())
        return context

    def form_valid(self, form):
        """Create user and account profile, then redirect to dashboard."""
        register_user_account(self.request, form.cleaned_data)
        messages.success(self.request, "Account created successfully.")
        return super().form_valid(form)

    def form_invalid(self, form):
        """Add feedback banner and re-render form errors."""
        messages.error(self.request, "Please correct the highlighted errors below.")
        return super().form_invalid(form)


class AccountLoginView(RoleContextMixin, AuthLoginView):
    """Authenticate existing users via email and password."""

    template_name = "accounts/login.html"
    authentication_form = EmailLoginForm
    redirect_authenticated_user = True

    def get_initial(self) -> dict:
        """Pre-populate hidden role field."""
        initial = super().get_initial()
        initial["role"] = self.get_role()
        return initial

    def form_valid(self, form):
        """Log user in and synchronize profile role and location into session."""
        response = super().form_valid(form)
        sync_account_session(
            self.request,
            form.get_user(),
            fallback_role=self.get_role(),
        )
        messages.success(self.request, "Logged in successfully.")
        return response

    def form_invalid(self, form):
        """Show authentication error feedback."""
        messages.error(self.request, "Invalid email or password.")
        return super().form_invalid(form)


class AccountLogoutView(AuthLogoutView):
    """Log out the current user via POST and redirect home."""

    next_page = reverse_lazy("core:home")


class DashboardView(LoginRequiredMixin, TemplateView):
    """Authenticated user workspace dashboard."""

    template_name = "accounts/dashboard.html"

    def get_context_data(self, **kwargs) -> dict:
        """Load account profile, role, and location for the logged-in user."""
        context = super().get_context_data(**kwargs)
        profile = (
            AccountProfile.objects.select_related("location__district__state__country")
            .filter(user=self.request.user)
            .first()
        )
        location = profile.location if profile else None
        if location is None:
            location_id = self.request.session.get("location_id")
            if location_id:
                location = (
                    Pincode.objects.select_related("district__state__country")
                    .filter(id=location_id)
                    .first()
                )

        name_parts = [
            self.request.user.first_name,
            profile.middle_name if profile else "",
            self.request.user.last_name,
        ]
        context["profile"] = profile
        context["full_name"] = " ".join(part.strip() for part in name_parts if part.strip())
        context["role"] = (
            profile.role
            if profile
            else self.request.session.get("role", DEFAULT_ROLE)
        )
        context["location"] = location
        return context
