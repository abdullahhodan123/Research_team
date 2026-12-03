"""Careers app: job openings + applications.

Seed openings are clearly-labelled SAMPLE postings with future
deadlines. Never present an expired real posting as live: the list
page shows only open postings and says honestly when there are none.
"""
from django.db import models
from django.urls import reverse
from django.utils import timezone


class JobOpening(models.Model):
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    department = models.CharField(max_length=120, blank=True)
    location = models.CharField(max_length=120, blank=True)
    job_type = models.CharField(max_length=60, default="Full-time")
    vacancy = models.PositiveIntegerField(default=1)
    deadline = models.DateField()
    description = models.TextField()
    requirements = models.TextField(blank=True, help_text="One requirement per line.")
    is_open = models.BooleanField(default=True, help_text="Untick to close the posting.")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["deadline", "title"]

    def get_absolute_url(self):
        return reverse("careers:detail", args=[self.slug])

    def __str__(self):
        return f"{self.title} — {self.location}"

    @property
    def is_live(self):
        return self.is_open and self.vacancy > 0 and self.deadline >= timezone.now().date()

    def requirement_items(self):
        return [x.strip() for x in (self.requirements or "").splitlines() if x.strip()]


class JobApplication(models.Model):
    STATUS_PENDING = "pending"
    STATUS_REVIEWED = "reviewed"
    STATUS_REJECTED = "rejected"
    STATUS_CHOICES = [
        (STATUS_PENDING, "Pending"),
        (STATUS_REVIEWED, "Reviewed"),
        (STATUS_REJECTED, "Rejected"),
    ]
    name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=30)
    job = models.ForeignKey(JobOpening, on_delete=models.CASCADE, related_name="applications")
    cover_note = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} <{self.email}> → {self.job.title}"
