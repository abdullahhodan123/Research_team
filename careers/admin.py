from django.contrib import admin
from .models import JobApplication, JobOpening


@admin.register(JobOpening)
class JobOpeningAdmin(admin.ModelAdmin):
    list_display = ("title", "department", "location", "job_type", "vacancy", "deadline", "is_open")
    search_fields = ("title", "description")
    list_filter = ("department", "job_type", "is_open")
    prepopulated_fields = {"slug": ("title",)}


@admin.register(JobApplication)
class JobApplicationAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "phone", "job", "status", "created_at")
    search_fields = ("name", "email", "job__title")
    list_filter = ("status", "job", "created_at")
    readonly_fields = ("created_at",)
