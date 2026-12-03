"""v3 careers tests: only live openings listed, detail + apply, closed 410."""
from datetime import date, timedelta

from django.core.cache import cache
from django.test import TestCase
from django.urls import reverse

from .models import JobApplication, JobOpening


def seed_job(**over):
    data = {"title": "Test Research Associate (Sample)", "department": "Research",
            "location": "Dhaka", "job_type": "Full-time", "vacancy": 1,
            "deadline": date.today() + timedelta(days=30),
            "description": "Sample opening.", "requirements": "BSc CSE",
            "is_open": True}
    data.update(over)
    job, _ = JobOpening.objects.get_or_create(
        slug=over.get("slug", "test-job"), defaults=data)
    return job


class CareerTests(TestCase):
    def test_list_shows_open_only_and_empty_message(self):
        r = self.client.get(reverse("careers:list"))
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "No open positions")
        seed_job()
        seed_job(slug="expired-job", title="Expired Job (Sample)",
                 deadline=date.today() - timedelta(days=1))
        r = self.client.get(reverse("careers:list"))
        self.assertContains(r, "Test Research Associate")
        self.assertNotContains(r, "Expired Job")

    def test_detail_and_apply(self):
        cache.clear()
        job = seed_job()
        r = self.client.get(reverse("careers:detail", args=["test-job"]))
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "BSc CSE")
        self.assertContains(r, "Apply for this Role")
        r = self.client.post(reverse("careers:detail", args=["test-job"]), {
            "name": "Ana", "email": "ana@example.com", "phone": "01700000000",
            "cover_note": "I would love this role."}, REMOTE_ADDR="127.0.0.51")
        self.assertEqual(r.status_code, 302)
        self.assertTrue(JobApplication.objects.filter(job=job, email="ana@example.com").exists())

    def test_closed_job_returns_410(self):
        seed_job(slug="closed-job", title="Closed Job (Sample)", is_open=False)
        r = self.client.get(reverse("careers:detail", args=["closed-job"]))
        self.assertEqual(r.status_code, 410)
        self.assertContains(r, "closed", status_code=410)

    def test_apply_rate_limit(self):
        cache.clear()
        seed_job()
        for i in range(6):
            r = self.client.post(reverse("careers:detail", args=["test-job"]), {
                "name": "Spam", "email": f"s{i}@example.com", "phone": "01",
                "cover_note": "spam"}, REMOTE_ADDR="127.0.0.52")
        self.assertEqual(r.status_code, 429)
