from django.contrib import admin
from .models import Programme, ProgrammeApplication


@admin.register(Programme)
class ProgrammeAdmin(admin.ModelAdmin):
    list_display = ("name", "kind", "duration", "fee_bdt", "is_published")
    search_fields = ("name", "description")
    list_filter = ("kind", "is_published")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(ProgrammeApplication)
class ProgrammeApplicationAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "phone", "programme", "status", "created_at")
    search_fields = ("name", "email", "programme__name")
    list_filter = ("status", "programme", "created_at")
    readonly_fields = ("created_at",)
