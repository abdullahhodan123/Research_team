"""Tools app: software tools + access requests.

All tools are SAMPLE placeholder entries. There are NO fake live
demos and NO fake download buttons: a tool either has a clearly
labelled sample download note or a 'Request access' form saved to
the DB. Never present a sample tool as a working download.
"""
from django.db import models
from django.urls import reverse


class Tool(models.Model):
    STATUS_REQUEST = "request"
    STATUS_DOWNLOAD_SAMPLE = "sample-download"
    STATUS_CHOICES = [
        (STATUS_REQUEST, "Request access"),
        (STATUS_DOWNLOAD_SAMPLE, "Sample download note"),
    ]
    name = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    version = models.CharField(max_length=40, blank=True)
    category = models.CharField(max_length=120, blank=True)
    description = models.TextField()
    features = models.TextField(blank=True, help_text="One feature per line.")
    platform = models.CharField(max_length=200, blank=True, help_text="e.g. Windows, Web, Linux.")
    how_to = models.TextField(blank=True, help_text="How to get / use this tool.")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_REQUEST)
    is_published = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def get_absolute_url(self):
        return reverse("tools:detail", args=[self.slug])

    def __str__(self):
        return f"{self.name} {self.version}".strip()

    def feature_items(self):
        return [x.strip() for x in (self.features or "").splitlines() if x.strip()]


class ToolRequest(models.Model):
    """A request for access to a tool. No login; admin replies offline."""
    name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=30, blank=True)
    tool = models.ForeignKey(Tool, on_delete=models.CASCADE, related_name="requests")
    message = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} <{self.email}> → {self.tool.name}"
