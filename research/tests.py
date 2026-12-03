from django.test import TestCase
from django.urls import reverse
from .models import Publication


class PublicationFilterTests(TestCase):
    def test_filter_by_year(self):
        Publication.objects.create(title="P1", authors="A", journal="J", year=2024, pub_type="journal")
        Publication.objects.create(title="P2", authors="A", journal="J", year=2025, pub_type="journal")
        r = self.client.get(reverse("research:publications") + "?year=2024")
        self.assertContains(r, "P1")
        self.assertNotContains(r, "P2")
