"""Reusable class-based view mixins."""

from apps.core.constants import ALLOWED_ROLES, DEFAULT_ROLE


class RoleContextMixin:
    """Resolve and validate account role from request parameters."""

    role_query_param = "role"

    def get_role(self) -> str:
        """Return a validated account role from POST or GET data."""
        raw_role = (
            self.request.POST.get(self.role_query_param)
            or self.request.GET.get(self.role_query_param)
            or DEFAULT_ROLE
        )
        return raw_role if raw_role in ALLOWED_ROLES else DEFAULT_ROLE

    def get_context_data(self, **kwargs):
        """Inject the resolved account role into template context."""
        context = super().get_context_data(**kwargs)
        context["role"] = self.get_role()
        return context
