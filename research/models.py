"""Research app: areas, projects, publications, team members.

ALL seed data is SAMPLE placeholder content — replace with the real
team's data before launch. Team members use initials avatars only;
no real-looking photos are invented.
"""
from django.db import models
from django.urls import reverse


class ResearchArea(models.Model):
    name = models.CharField(max_length=120)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=10, default="🧬", blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "name"]

    def __str__(self):
        return self.name


class TeamMember(models.Model):
    """Sample placeholder person. Photo is optional; templates show
    initials avatars when no photo is uploaded — never an invented face."""
    name = models.CharField(max_length=120)
    role = models.CharField(max_length=120)
    photo = models.ImageField(upload_to="team/", blank=True, null=True)
    expertise = models.CharField(max_length=200, blank=True)
    bio = models.TextField(blank=True)
    email = models.EmailField(blank=True)
    is_lead = models.BooleanField(default=False, help_text="Sample team lead flag.")
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "name"]

    def __str__(self):
        return f"{self.name} — {self.role}"

    @property
    def initials(self):
        return "".join(w[0] for w in self.name.replace(".", "").split() if w)[:2].upper()


class Project(models.Model):
    STATUS_ONGOING = "ongoing"
    STATUS_COMPLETED = "completed"
    STATUS_CHOICES = [(STATUS_ONGOING, "Ongoing"), (STATUS_COMPLETED, "Completed")]

    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    area = models.ForeignKey(ResearchArea, on_delete=models.SET_NULL, null=True, blank=True, related_name="projects")
    lead = models.ForeignKey(TeamMember, on_delete=models.SET_NULL, null=True, blank=True, related_name="led_projects")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_ONGOING)
    year = models.PositiveIntegerField(null=True, blank=True)
    summary = models.TextField()
    description = models.TextField(blank=True)
    is_featured = models.BooleanField(default=False)

    class Meta:
        ordering = ["-year", "title"]

    def get_absolute_url(self):
        return reverse("research:project_detail", args=[self.slug])

    def __str__(self):
        return self.title


class Publication(models.Model):
    TYPE_JOURNAL = "journal"
    TYPE_CONFERENCE = "conference"
    TYPE_PREPRINT = "preprint"
    TYPE_CHOICES = [
        (TYPE_JOURNAL, "Journal article"),
        (TYPE_CONFERENCE, "Conference paper"),
        (TYPE_PREPRINT, "Preprint"),
    ]
    title = models.CharField(max_length=300)
    authors = models.CharField(max_length=400, help_text="Sample author list, e.g. 'A. Sample, B. Example'")
    journal = models.CharField(max_length=200, blank=True)
    year = models.PositiveIntegerField()
    pub_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default=TYPE_JOURNAL)
    doi = models.CharField(max_length=200, blank=True, help_text="DOI or full URL, e.g. https://doi.org/10.xxxx/…")
    abstract = models.TextField(blank=True)

    class Meta:
        ordering = ["-year", "title"]

    def __str__(self):
        return f"{self.title} ({self.year})"

    @property
    def doi_url(self):
        if not self.doi:
            return ""
        return self.doi if self.doi.startswith("http") else f"https://doi.org/{self.doi}"
