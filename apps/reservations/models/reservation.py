from django.conf import settings
from django.db import models
from decimal import Decimal
from django.core.validators import MinValueValidator

from apps.base.timestamp import TimestampModel


class Reservation(TimestampModel):

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        CONFIRMED = "confirmed", "Confirmed"
        REJECTED = "rejected", "Rejected"
        CANCELLED = "cancelled", "Cancelled"
        COMPLETED = "completed", "Completed"
        EXPIRED = "expired", "Expired"

    renter = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="reservations",
        verbose_name="Renter"
    )

    listing = models.ForeignKey(
        "listings.Listing",
        on_delete=models.PROTECT,
        related_name="reservations",
        verbose_name="Listing"
    )

    start_date = models.DateField(verbose_name="Start date")
    end_date = models.DateField(verbose_name="End date")

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
        verbose_name="Status"
    )

    price_at_booking = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
        verbose_name="Price at booking"
    )

    class Meta:
        verbose_name = "Reservation"
        verbose_name_plural = "Reservations"

        ordering = ["-created_at"]

        constraints = [
            models.CheckConstraint(
                condition=models.Q(
                    end_date__gt=models.F("start_date")
                ),
                name="reservation_valid_dates"
            ),
            models.CheckConstraint(
                condition=models.Q(
                    price_at_booking__gte=Decimal("0.01")
                ),
                name="reservation_valid_price"
            ),
        ]

        indexes = [
            models.Index(
                fields=["listing", "status", "start_date", "end_date"],
                name="reservation_dates_idx"
            ),
            models.Index(
                fields=["renter", "status"],
                name="reservation_renter_idx"
            ),
        ]

    def __str__(self):
        return f"{self.renter} - {self.listing}"