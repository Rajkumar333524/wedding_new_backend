from django.db import models
from django.contrib.auth.models import User


class Wedding(models.Model):
    owner = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="weddings",
    )

    bride_name = models.CharField(max_length=100)
    groom_name = models.CharField(max_length=100)
    location = models.CharField(max_length=200, blank=True)
    date = models.CharField(max_length=50, blank=True)

    def __str__(self):
        return f"{self.bride_name} ❤️ {self.groom_name}"


class Guest(models.Model):
    wedding = models.ForeignKey(
        Wedding,
        on_delete=models.CASCADE,
        related_name="guests",
    )

    name_en = models.CharField(max_length=100, blank=True)
    name_hi = models.CharField(max_length=100, blank=True)

    address_en = models.TextField(blank=True)
    address_hi = models.TextField(blank=True)

    gift_en = models.CharField(max_length=100, blank=True)
    gift_hi = models.CharField(max_length=100, blank=True)

    given = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    taken = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    type = models.CharField(max_length=20, default="Given")
    date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name_hi or self.name_en