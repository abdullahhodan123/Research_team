"""Services app: service catalogue + quote requests.

All seed content is SAMPLE placeholder — replace with the real team's
services before launch. Categories follow the live Dawn of
Bioinformatics services page (dawnofbioinformatics.com/services/);
no content is copied verbatim from that site.
"""
from django.db import models
from django.urls import reverse


class ServiceCategory(models.Model):
    name = models.CharField(max_length=120)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "name"]
        verbose_name_plural = "Service categories"

    def __str__(self):
        return self.name


class Service(models.Model):
    name = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    category = models.ForeignKey(ServiceCategory, on_delete=models.SET_NULL, null=True, blank=True, related_name="services")
    short_description = models.TextField(help_text="One or two sentences shown on the list page.")
    description = models.TextField()
    workflow_steps = models.TextField(blank=True, help_text="One step per line.")
    tools_used = models.TextField(blank=True, help_text="One tool per line.")
    deliverables = models.TextField(blank=True, help_text="One deliverable per line.")
    features = models.TextField(blank=True, help_text="One feature per line.")
    faq = models.TextField(blank=True, help_text="FAQ as 'Question? Answer' pairs, one per line, separated by ' | '.")
    is_published = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["category__order", "name"]

    def get_absolute_url(self):
        return reverse("services:detail", args=[self.slug])

    def __str__(self):
        return self.name

    def _lines(self, text):
        return [x.strip() for x in (text or "").splitlines() if x.strip()]

    def workflow_items(self):
        return self._lines(self.workflow_steps)

    def tools_items(self):
        return self._lines(self.tools_used)

    def deliverable_items(self):
        return self._lines(self.deliverables)

    def feature_items(self):
        return self._lines(self.features)

    def faq_items(self):
        items = []
        for line in self._lines(self.faq):
            if " | " in line:
                q, a = line.split(" | ", 1)
                items.append((q.strip(), a.strip()))
            else:
                items.append((line, ""))
        return items


class ServiceRequest(models.Model):
    """A quote request for a service. No login; admin replies offline."""
    name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=30)
    service = models.ForeignKey(Service, on_delete=models.CASCADE, related_name="requests")
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} <{self.email}> → {self.service.name}"
