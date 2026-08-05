from django.db import models


class Wedding(models.Model):
    bride_name = models.CharField(max_length=100)
    groom_name = models.CharField(max_length=100)
    location = models.CharField(max_length=200)
    date = models.CharField(max_length=50)

    def __str__(self):
        return f"{self.bride_name} ❤️ {self.groom_name}"


class Guest(models.Model):
    wedding = models.ForeignKey(Wedding, on_delete=models.CASCADE, related_name='guests')
    name = models.CharField(max_length=100)
    address = models.TextField()
    amount = models.PositiveIntegerField(default=0)
    gift = models.CharField(max_length=100, blank=True)
    created = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name
