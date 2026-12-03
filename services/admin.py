from django.contrib import admin
from .models import Service, ServiceCategory, ServiceRequest


@admin.register(ServiceCategory)
class ServiceCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "order")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "is_published")
    search_fields = ("name", "short_description", "description")
    list_filter = ("category", "is_published")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(ServiceRequest)
class ServiceRequestAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "phone", "service", "created_at")
    search_fields = ("name", "email", "service__name")
    list_filter = ("service", "created_at")
    readonly_fields = ("name", "email", "phone", "service", "message", "created_at")
