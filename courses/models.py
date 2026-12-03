"""Courses app: courses, modules, enrollment requests.

No login, no user accounts. Anyone can request enrollment in a course
from the course detail page (name, email, phone, optional note); the
request is saved as PENDING and an admin reviews it in /admin/ and
marks it CONFIRMED after manual/offline payment.

No real payment gateway is integrated. Do not present this as an
online payment.
"""
from django.db import models
from django.urls import reverse


class Course(models.Model):
    TYPE_ONLINE_LIVE = "online-live"
    TYPE_SELF_PACED = "self-paced"
    TYPE_OFFLINE = "offline"
    TYPE_WORKSHOP = "workshop"
    TYPE_CHOICES = [
        (TYPE_ONLINE_LIVE, "Online Live"),
        (TYPE_SELF_PACED, "Self-paced"),
        (TYPE_OFFLINE, "Offline"),
        (TYPE_WORKSHOP, "Workshop"),
    ]
    LEVEL_BEGINNER = "beginner"
    LEVEL_INTERMEDIATE = "intermediate"
    LEVEL_ADVANCED = "advanced"
    LEVEL_CHOICES = [
        (LEVEL_BEGINNER, "Beginner"),
        (LEVEL_INTERMEDIATE, "Intermediate"),
        (LEVEL_ADVANCED, "Advanced"),
    ]

    name = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    course_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default=TYPE_SELF_PACED)
    level = models.CharField(max_length=20, choices=LEVEL_CHOICES, default=LEVEL_BEGINNER)
    language = models.CharField(max_length=60, default="English / Bangla")
    price_bdt = models.PositiveIntegerField(help_text="Price in BDT (৳). 0 = free.")
    duration_weeks = models.PositiveIntegerField(default=4)
    duration_hours = models.PositiveIntegerField(default=10)
    total_videos = models.PositiveIntegerField(default=0)
    total_lessons = models.PositiveIntegerField(default=0)
    seats = models.PositiveIntegerField(default=30, help_text="Total seats; enrollment stops when full.")
    instructor = models.ForeignKey("research.TeamMember", on_delete=models.SET_NULL, null=True, blank=True, related_name="courses")
    description = models.TextField()
    what_you_learn = models.TextField(blank=True, help_text="One item per line.")
    requirements = models.TextField(blank=True, help_text="One item per line.")
    is_published = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def get_absolute_url(self):
        return reverse("courses:detail", args=[self.slug])

    def __str__(self):
        return self.name

    @property
    def enrolled_count(self):
        # Pending + confirmed requests hold a seat; cancelled ones do not.
        return self.enrollment_requests.exclude(status=EnrollmentRequest.STATUS_CANCELLED).count()

    @property
    def seats_left(self):
        return max(0, self.seats - self.enrolled_count)

    @property
    def is_full(self):
        return self.seats_left <= 0

    def learn_items(self):
        return [x.strip() for x in self.what_you_learn.splitlines() if x.strip()]

    def requirement_items(self):
        return [x.strip() for x in self.requirements.splitlines() if x.strip()]


class CourseModule(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="modules")
    order = models.PositiveIntegerField(default=0)
    title = models.CharField(max_length=200)
    lessons_count = models.PositiveIntegerField(default=0)
    videos_count = models.PositiveIntegerField(default=0)
    duration_minutes = models.PositiveIntegerField(default=0)
    summary = models.TextField(blank=True)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return f"{self.course.name} — Module {self.order}: {self.title}"


class EnrollmentRequest(models.Model):
    """A no-login enrollment request. Admin confirms after manual payment."""
    STATUS_PENDING = "pending"
    STATUS_CONFIRMED = "confirmed"
    STATUS_CANCELLED = "cancelled"
    STATUS_CHOICES = [
        (STATUS_PENDING, "Pending"),
        (STATUS_CONFIRMED, "Confirmed"),
        (STATUS_CANCELLED, "Cancelled"),
    ]
    name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=30)
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="enrollment_requests")
    note = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} <{self.email}> → {self.course.name} ({self.get_status_display()})"
