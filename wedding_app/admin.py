from django.contrib import admin
from .models import Wedding, Guest

@admin.register(Wedding)
class WeddingAdmin(admin.ModelAdmin):
    list_display = ('id', 'bride_name', 'groom_name', 'date', 'location')
    list_filter = ('date',)
    search_fields = ('bride_name', 'groom_name', 'location')
    ordering = ('-id',)

    fieldsets = (
        ("Wedding Details", {
            'fields': ('bride_name', 'groom_name', 'date', 'location')
        }),
    )

@admin.register(Guest)
class GuestAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'wedding', 'amount', 'gift', 'created')
    list_filter = ('wedding', 'created')
    search_fields = ('name', 'address')
    ordering = ('-created',)

    fieldsets = (
        ("Guest Information", {
            'fields': ('wedding', 'name', 'address')
        }),
        ("Contribution Details", {
            'fields': ('amount', 'gift')
        }),
    )
