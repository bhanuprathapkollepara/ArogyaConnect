"""Location and shared abstract models for the core application."""

from django.db import models


class TimeStampedModel(models.Model):
    """Abstract base model that tracks creation and modification timestamps."""

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class Country(TimeStampedModel):
    """Country master record."""

    name = models.CharField(max_length=100, unique=True)

    def __str__(self) -> str:
        return self.name


class State(TimeStampedModel):
    """State or province belonging to a country."""

    country = models.ForeignKey(
        Country,
        on_delete=models.CASCADE,
        related_name="states",
    )
    name = models.CharField(max_length=100)

    class Meta:
        unique_together = ("country", "name")

    def __str__(self) -> str:
        return f"{self.name}, {self.country.name}"


class District(TimeStampedModel):
    """District belonging to a state."""

    state = models.ForeignKey(
        State,
        on_delete=models.CASCADE,
        related_name="districts",
    )
    name = models.CharField(max_length=100)

    class Meta:
        unique_together = ("state", "name")

    def __str__(self) -> str:
        return f"{self.name}, {self.state.name}"


class Pincode(TimeStampedModel):
    """Postal PIN code belonging to a district."""

    district = models.ForeignKey(
        District,
        on_delete=models.CASCADE,
        related_name="pincodes",
        null=True,
        blank=True,
    )
    pincode = models.CharField(max_length=10)

    def __str__(self) -> str:
        district_name = self.district.name if self.district_id else "District not set"
        return f"{self.pincode} - {district_name}"
