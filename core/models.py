"""Core app: contact messages, news, FAQs."""
from django.db import models
from django.urls import reverse


class ContactMessage(models.Model):
    name = models.CharField(max_length=120)
    email = models.EmailField()
    subject = models.CharField(max_length=200, blank=True)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} <{self.email}> — {self.created_at:%Y-%m-%d}"


class NewsPost(models.Model):
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    author = models.CharField(max_length=120, default="Research Team")
    excerpt = models.TextField()
    content = models.TextField()
    published_at = models.DateTimeField()
    is_published = models.BooleanField(default=True)

    class Meta:
        ordering = ["-published_at"]

    def get_absolute_url(self):
        return reverse("core:news_detail", args=[self.slug])

    def __str__(self):
        return self.title


class Branch(models.Model):
    """A team branch office. Addresses are SAMPLE placeholders —
    replace with the real addresses before launch. No phone number
    is invented for a real person; the sample numbers below are
    placeholders in the seed data, not real lines."""
    name = models.CharField(max_length=120)
    slug = models.SlugField(unique=True)
    city = models.CharField(max_length=120)
    address = models.TextField()
    phone = models.CharField(max_length=30, blank=True)
    email = models.EmailField(blank=True)
    hours = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering = ["name"]

    def get_absolute_url(self):
        return reverse("core:branch_detail", args=[self.slug])

    def __str__(self):
        return f"{self.name} — {self.city}"


class FAQ(models.Model):
    question = models.CharField(max_length=300)
    answer = models.TextField()
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "question"]

    def __str__(self):
        return self.question
