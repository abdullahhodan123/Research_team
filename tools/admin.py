from django.contrib import admin
from .models import Tool, ToolRequest


@admin.register(Tool)
class ToolAdmin(admin.ModelAdmin):
    list_display = ("name", "version", "category", "status", "is_published")
    search_fields = ("name", "description")
    list_filter = ("category", "status", "is_published")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(ToolRequest)
class ToolRequestAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "tool", "created_at")
    search_fields = ("name", "email", "tool__name")
    list_filter = ("tool", "created_at")
    readonly_fields = ("name", "email", "phone", "tool", "message", "created_at")
