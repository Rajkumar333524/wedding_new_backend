from django.contrib import admin
from .models import Wedding, Guest


@admin.register(Wedding)
class WeddingAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "bride_name",
        "groom_name",
        "location",
        "date",
        "owner",
    )

    search_fields = (
        "bride_name",
        "groom_name",
        "location",
    )

    list_filter = (
        "date",
        "owner",
    )


@admin.register(Guest)
class GuestAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "name_hi",
        "name_en",
        "given",
        "taken",
        "type",
        "date",
        "wedding",
    )

    search_fields = (
        "name_en",
        "name_hi",
        "address_en",
        "address_hi",
        "gift_en",
        "gift_hi",
    )

    list_filter = (
        "type",
        "date",
    )

    ordering = (
        "-date",
    )