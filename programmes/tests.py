"""v3 programmes tests: grouped list, detail + apply form, rate limit."""
from django.core.cache import cache
from django.test import TestCase
from django.urls import reverse

from .models import Programme, ProgrammeApplication


def seed_programme():
    prog, _ = Programme.objects.get_or_create(
        slug="test-cadd",
        defaults={"name": "Test CADD A to Z", "kind": Programme.KIND_SHORT_COURSE,
                  "description": "Sample short course.", "duration": "4 days",
                  "fee_bdt": 5500, "is_published": True})
    return prog


class ProgrammeTests(TestCase):
    def test_list_grouped_and_detail_200(self):
        seed_programme()
        r = self.client.get(reverse("programmes:list"))
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "Test CADD A to Z")
        self.assertContains(r, "Short Course")
        r = self.client.get(reverse("programmes:detail", args=["test-cadd"]))
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "5500")
        self.assertContains(r, "4 days")
        self.assertContains(r, "Apply Now")
        self.assertContains(r, 'name="phone"')

    def test_apply_saves_and_rate_limited(self):
        cache.clear()
        prog = seed_programme()
        r = self.client.post(reverse("programmes:detail", args=["test-cadd"]), {
            "name": "Ana", "email": "ana@example.com", "phone": "01700000000",
            "message": "Keen to join."}, REMOTE_ADDR="127.0.0.41")
        self.assertEqual(r.status_code, 302)
        app = ProgrammeApplication.objects.get(programme=prog)
        self.assertEqual(app.status, ProgrammeApplication.STATUS_PENDING)
        for i in range(6):
            r = self.client.post(reverse("programmes:detail", args=["test-cadd"]), {
                "name": "Spam", "email": f"s{i}@example.com", "phone": "01",
                "message": "spam"}, REMOTE_ADDR="127.0.0.42")
        self.assertEqual(r.status_code, 429)
