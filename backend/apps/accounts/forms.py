"""Forms for user registration and authentication."""

import re

from django import forms
from django.contrib.auth import authenticate, get_user_model
from django.contrib.auth.password_validation import validate_password
from django.utils import timezone

from apps.core.constants import AccountRole, DEFAULT_ROLE
from apps.accounts.models import AccountProfile, MedicalReport


USERNAME_PATTERN = re.compile(r"^[A-Za-z0-9_.-]+$")


class SignupForm(forms.Form):
    """Validate new account registration details."""

    GENDER_CHOICES = (
        ("", "Select Gender"),
        ("male", "Male"),
        ("female", "Female"),
        ("other", "Other"),
        ("prefer_not_to_say", "Prefer not to say"),
    )

    role = forms.ChoiceField(choices=AccountRole.choices, initial=DEFAULT_ROLE)
    first_name = forms.CharField(max_length=150)
    middle_name = forms.CharField(max_length=150, required=False)
    last_name = forms.CharField(max_length=150)
    date_of_birth = forms.DateField()
    gender = forms.ChoiceField(choices=GENDER_CHOICES, required=False)
    email = forms.EmailField()
    mobile_number = forms.CharField(max_length=20)
    country = forms.CharField(max_length=100)
    state = forms.CharField(max_length=100, required=False)
    district = forms.CharField(max_length=100, required=False)
    pincode = forms.CharField(max_length=10)
    username = forms.CharField(min_length=3, max_length=30)
    password = forms.CharField(widget=forms.PasswordInput, min_length=8)
    confirm_password = forms.CharField(widget=forms.PasswordInput)
    terms = forms.BooleanField(
        error_messages={"required": "You must agree to the Terms and Conditions."}
    )
    privacy = forms.BooleanField(
        error_messages={"required": "You must agree to the Privacy Policy."}
    )
    notifications = forms.BooleanField(required=False)

    def clean_username(self) -> str:
        """Ensure username matches allowed characters and is unique."""
        username = self.cleaned_data["username"].strip()
        if not USERNAME_PATTERN.match(username):
            raise forms.ValidationError(
                "Username can contain only letters, numbers, dots, underscores, and hyphens."
            )
        user_model = get_user_model()
        if user_model.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError("This username is already taken.")
        return username

    def clean_email(self) -> str:
        """Normalize email and enforce uniqueness."""
        email = self.cleaned_data["email"].strip().lower()
        user_model = get_user_model()
        if user_model.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("This email is already registered.")
        return email

    def clean_date_of_birth(self):
        """Reject future dates of birth."""
        date_of_birth = self.cleaned_data["date_of_birth"]
        if date_of_birth > timezone.localdate():
            raise forms.ValidationError("Date of birth cannot be in the future.")
        return date_of_birth

    def clean_mobile_number(self) -> str:
        """Validate 10 to 15 numeric digits for mobile numbers."""
        raw_mobile = self.cleaned_data["mobile_number"]
        digits = re.sub(r"[\s()-]", "", raw_mobile)
        if not re.fullmatch(r"[0-9]{10,15}", digits):
            raise forms.ValidationError(
                "Enter a valid mobile number with 10 to 15 digits."
            )
        return digits

    def clean_password(self) -> str:
        """Validate password against Django's configured password validators."""
        password = self.cleaned_data["password"]
        validate_password(password)
        return password

    def clean(self) -> dict:
        """Verify password and confirm_password match."""
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")
        if password and confirm_password and password != confirm_password:
            self.add_error("confirm_password", "Passwords do not match.")
        return cleaned_data


class EmailLoginForm(forms.Form):
    """Authenticate a user via email address and password."""

    role = forms.ChoiceField(
        choices=AccountRole.choices,
        initial=DEFAULT_ROLE,
        required=False,
    )
    email = forms.EmailField()
    password = forms.CharField(widget=forms.PasswordInput, strip=False)

    def __init__(self, request=None, *args, **kwargs):
        self.request = request
        self.user_cache = None
        super().__init__(*args, **kwargs)

    def clean_email(self) -> str:
        """Normalize submitted email address."""
        return self.cleaned_data["email"].strip().lower()

    def clean(self) -> dict:
        """Resolve user by email and verify credentials."""
        cleaned_data = super().clean()
        email = cleaned_data.get("email")
        password = cleaned_data.get("password")

        if email and password:
            user_model = get_user_model()
            try:
                username = user_model.objects.get(email__iexact=email).username
            except (user_model.DoesNotExist, user_model.MultipleObjectsReturned):
                username = None

            self.user_cache = (
                authenticate(self.request, username=username, password=password)
                if username
                else None
            )
            if self.user_cache is None:
                raise forms.ValidationError("Invalid email or password.")
            if not self.user_cache.is_active:
                raise forms.ValidationError("This account is inactive.")

        return cleaned_data

    def get_user(self):
        """Return the authenticated user instance."""
        return self.user_cache


class ProfileImageForm(forms.ModelForm):
    """Update a patient's or doctor's dashboard profile image."""

    class Meta:
        model = AccountProfile
        fields = ("profile_image",)


class MedicalReportForm(forms.ModelForm):
    """Upload a medical report document for a patient."""

    class Meta:
        model = MedicalReport
        fields = ("title", "report_file")

        widgets = {
            "title": forms.TextInput(attrs={"placeholder": "Report title"}),
            "report_file": forms.ClearableFileInput(attrs={"accept": ".pdf,.jpg,.jpeg,.png,.doc,.docx"}),
        }
