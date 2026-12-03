"""v3 services tests: list/search/filter, detail + quote form, rate limit."""
from django.core.cache import cache
from django.test import TestCase
from django.urls import reverse

from .models import Service, ServiceCategory, ServiceRequest


def seed_service():
    cat, _ = ServiceCategory.objects.get_or_create(
        slug="docking", defaults={"name": "Docking", "order": 1})
    svc, _ = Service.objects.get_or_create(
        slug="test-docking",
        defaults={"name": "Test Docking Service", "category": cat,
                  "short_description": "Sample docking service.",
                  "description": "Full description.",
                  "workflow_steps": "Step one\nStep two",
                  "tools_used": "AutoDock Vina",
                  "deliverables": "Ranked list",
                  "features": "Fast screening",
                  "faq": "How long? | Two weeks.",
                  "is_published": True})
    return svc


class ServiceListTests(TestCase):
    def test_list_200_and_search_filter(self):
        seed_service()
        r = self.client.get(reverse("services:list"))
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "Test Docking Service")
        r = self.client.get(reverse("services:list") + "?q=zzzz")
        self.assertNotContains(r, "Test Docking Service")
        r = self.client.get(reverse("services:list") + "?category=docking")
        self.assertContains(r, "Test Docking Service")
        r = self.client.get(reverse("services:list") + "?category=nope")
        self.assertNotContains(r, "Test Docking Service")

    def test_detail_200_shows_workflow_tools_faq(self):
        seed_service()
        r = self.client.get(reverse("services:detail", args=["test-docking"]))
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "Step one")
        self.assertContains(r, "AutoDock Vina")
        self.assertContains(r, "Ranked list")
        self.assertContains(r, "How long?")
        self.assertContains(r, "Request a Quote")
        self.assertContains(r, 'name="message"')

    def test_detail_404_for_unpublished(self):
        svc = seed_service()
        svc.is_published = False
        svc.save()
        self.assertEqual(self.client.get(reverse("services:detail", args=["test-docking"])).status_code, 404)


class ServiceRequestTests(TestCase):
    def setUp(self):
        cache.clear()
        self.svc = seed_service()

    def test_quote_form_saves(self):
        r = self.client.post(reverse("services:detail", args=["test-docking"]), {
            "name": "Ana", "email": "ana@example.com", "phone": "01700000000",
            "message": "Please quote my project."}, REMOTE_ADDR="127.0.0.21")
        self.assertEqual(r.status_code, 302)
        req = ServiceRequest.objects.get(service=self.svc)
        self.assertEqual(req.name, "Ana")
        self.assertEqual(req.message, "Please quote my project.")

    def test_quote_rate_limit(self):
        for i in range(6):
            r = self.client.post(reverse("services:detail", args=["test-docking"]), {
                "name": "Spam", "email": f"s{i}@example.com", "phone": "01",
                "message": "spam"}, REMOTE_ADDR="127.0.0.22")
        self.assertEqual(r.status_code, 429)
