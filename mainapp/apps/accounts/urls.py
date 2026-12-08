"""URL routing for the accounts application."""

from django.urls import path

from apps.accounts.views import (
    AccountLoginView,
    AccountLogoutView,
    DashboardView,
    SignupView,
)

app_name = "accounts"

urlpatterns = [
    path("signup/", SignupView.as_view(), name="signup"),
    path("login/", AccountLoginView.as_view(), name="login"),
    path("logout/", AccountLogoutView.as_view(), name="logout"),
    path("dashboard/", DashboardView.as_view(), name="dashboard"),
]
