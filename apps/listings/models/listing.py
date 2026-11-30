from decimal import Decimal

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models

from apps.base.timestamp import TimestampModel


class Listing(TimestampModel):

    class PropertyType(models.TextChoices):
        APARTMENT = "apartment", "Apartment"
        HOUSE = "house", "House"
        STUDIO = "studio", "Studio"
        OTHER = "other", "Other"
        ROOM = "room", "Room"

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="listings",
        verbose_name="Owner"
    )

    title = models.CharField(max_length=255, verbose_name="Title")
    description = models.TextField(verbose_name="Description")

    city = models.CharField(max_length=100, verbose_name="City")
    district = models.CharField(max_length=100, blank=True, verbose_name="District")
    address = models.CharField(max_length=255, verbose_name="Address")
    postal_code = models.CharField(max_length=5, verbose_name="Postal code")
    unit = models.CharField(max_length=100, blank=True, verbose_name="Unit")

    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
        verbose_name="Price"
    )

    rooms = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1)],
        verbose_name="Number of rooms"
    )

    property_type = models.CharField(
        max_length=20,
        choices=PropertyType.choices,
        verbose_name="Property type"
    )

    floor = models.SmallIntegerField(
        null=True,
        blank=True,
        verbose_name="Floor"
    )

    has_balcony = models.BooleanField(
        default=False,
        verbose_name="Has balcony"
    )

    is_active = models.BooleanField(
        default=True,
        verbose_name="Is active"
    )

    class Meta:
        verbose_name = "Listing"
        verbose_name_plural = "Listings"

        ordering = ["-created_at"]

        constraints = [
            models.CheckConstraint(
                condition=models.Q(price__gte=Decimal("0.01")),
                name="listing_price_gte_001"
            ),
            models.CheckConstraint(
                condition=models.Q(rooms__gte=1),
                name="listing_rooms_gte_1"
            ),
        ]

        indexes = [
            models.Index(
                fields=["is_active", "price"],
                name="listing_active_price_idx"
            ),
            models.Index(
                fields=["city", "is_active"],
                name="listing_city_active_idx"
            ),
            models.Index(
                fields=["is_active", "-created_at"],
                name="listing_active_date_idx"
            ),
        ]

    def __str__(self):
        return self.title