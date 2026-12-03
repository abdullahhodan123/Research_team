from django.contrib import admin
from .models import Project, Publication, ResearchArea, TeamMember


@admin.register(ResearchArea)
class ResearchAreaAdmin(admin.ModelAdmin):
    list_display = ("name", "order")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(TeamMember)
class TeamMemberAdmin(admin.ModelAdmin):
    list_display = ("name", "role", "photo", "expertise", "is_lead", "is_active")
    search_fields = ("name", "role", "expertise")
    list_filter = ("is_lead", "is_active")


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ("title", "area", "lead", "status", "year", "is_featured")
    search_fields = ("title", "summary")
    list_filter = ("status", "area", "year")
    prepopulated_fields = {"slug": ("title",)}


@admin.register(Publication)
class PublicationAdmin(admin.ModelAdmin):
    list_display = ("title", "journal", "year", "pub_type")
    search_fields = ("title", "authors", "journal")
    list_filter = ("year", "pub_type")
