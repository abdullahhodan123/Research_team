"""Programmes app: IBAI-style training programmes + BSDS items.

Kept separate from the paid Courses app: programmes are short
trainings, internships, thesis support and BSDS community items;
courses are the priced course catalogue. All seed content is SAMPLE.
"""
from django.db import models
from django.urls import reverse


class Programme(models.Model):
    KIND_SHORT_COURSE = "short-course"
    KIND_ONLINE_TRAINING = "online-training"
    KIND_OFFLINE_TRAINING = "offline-training"
    KIND_INTERNSHIP = "internship"
    KIND_THESIS_SUPPORT = "thesis-support"
    KIND_BSDS_SEMINAR = "bsds-seminar"
    KIND_BSDS_COORDINATOR = "bsds-coordinator"
    KIND_BSDS_TALK = "bsds-talk"
    KIND_BSDS_COLLABORATION = "bsds-collaboration"
    KIND_CHOICES = [
        (KIND_SHORT_COURSE, "Short Course"),
        (KIND_ONLINE_TRAINING, "Online Training"),
        (KIND_OFFLINE_TRAINING, "Offline Training"),
        (KIND_INTERNSHIP, "Internship"),
        (KIND_THESIS_SUPPORT, "Thesis Support"),
        (KIND_BSDS_SEMINAR, "BSDS — On-Campus Seminar"),
        (KIND_BSDS_COORDINATOR, "BSDS — Campus Coordinator"),
        (KIND_BSDS_TALK, "BSDS — Research Talk"),
        (KIND_BSDS_COLLABORATION, "BSDS — Collaboration"),
    ]
    name = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    kind = models.CharField(max_length=30, choices=KIND_CHOICES, default=KIND_SHORT_COURSE)
    description = models.TextField()
    duration = models.CharField(max_length=120, blank=True, help_text="e.g. 4 days, 3 months.")
    fee_bdt = models.PositiveIntegerField(null=True, blank=True, help_text="Fee in BDT (৳). Leave blank if free / to be confirmed.")
    is_published = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["kind", "name"]

    def get_absolute_url(self):
        return reverse("programmes:detail", args=[self.slug])

    def __str__(self):
        return f"{self.name} ({self.get_kind_display()})"


class ProgrammeApplication(models.Model):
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
    programme = models.ForeignKey(Programme, on_delete=models.CASCADE, related_name="applications")
    message = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} <{self.email}> → {self.programme.name} ({self.get_status_display()})"
