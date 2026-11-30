from django.db import models
from django.contrib.auth.models import AbstractUser

from apps.base.timestamp import TimestampModel
from .managers import UserManager


class User(AbstractUser, TimestampModel):
    username = None

    email = models.EmailField(
        unique=True,
        verbose_name="Email address"
    )

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["first_name"]

    objects = UserManager()

    class Meta:
        verbose_name = "User"
        verbose_name_plural = "Users"

    def __str__(self):
        return self.email
