from django.contrib import admin
from .models import Course, CourseModule, EnrollmentRequest


class CourseModuleInline(admin.TabularInline):
    model = CourseModule
    extra = 0


@admin.register(CourseModule)
class CourseModuleAdmin(admin.ModelAdmin):
    list_display = ("course", "title", "order", "lessons_count", "videos_count", "duration_minutes")
    search_fields = ("title", "course__name")
    list_filter = ("course",)


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("name", "course_type", "level", "price_bdt", "duration_weeks", "total_videos", "total_lessons", "seats", "is_published")
    search_fields = ("name", "description")
    list_filter = ("course_type", "level", "is_published")
    prepopulated_fields = {"slug": ("name",)}
    inlines = [CourseModuleInline]


@admin.register(EnrollmentRequest)
class EnrollmentRequestAdmin(admin.ModelAdmin):
    """Admin reviews no-login enrollment requests here and confirms
    them (PENDING -> CONFIRMED) after manual/offline payment."""
    list_display = ("name", "email", "phone", "course", "status", "created_at")
    search_fields = ("name", "email", "phone", "course__name")
    list_filter = ("status", "course", "created_at")
    readonly_fields = ("created_at",)
