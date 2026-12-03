"""v2 course tests: search/filter + no-login enrollment requests."""
from django.core.cache import cache
from django.test import TestCase
from django.urls import reverse

from core.tests import seed_minimal
from .models import Course, EnrollmentRequest


class CourseSearchTests(TestCase):
    def test_search_by_name(self):
        seed_minimal()
        r = self.client.get(reverse("courses:list") + "?q=Test")
        self.assertContains(r, "Test Course")
        r = self.client.get(reverse("courses:list") + "?q=zzzz")
        self.assertNotContains(r, "Test Course")

    def test_filter_by_level(self):
        seed_minimal()
        r = self.client.get(reverse("courses:list") + "?level=advanced")
        self.assertNotContains(r, "Test Course")
        r = self.client.get(reverse("courses:list") + "?level=beginner")
        self.assertContains(r, "Test Course")


class EnrollmentRequestTests(TestCase):
    def setUp(self):
        cache.clear()
        self.course = seed_minimal()

    def _post(self, email="ana@example.com", ip="127.0.0.11", **over):
        data = {"name": "Ana Example", "email": email, "phone": "01700000000", "note": ""}
        data.update(over)
        return self.client.post(
            reverse("courses:detail", args=["test-course"]), data, REMOTE_ADDR=ip)

    def test_enroll_form_works_without_login(self):
        r = self._post()
        self.assertEqual(r.status_code, 302)
        req = EnrollmentRequest.objects.get(course=self.course, email="ana@example.com")
        self.assertEqual(req.status, EnrollmentRequest.STATUS_PENDING)
        self.assertEqual(req.name, "Ana Example")
        self.assertEqual(req.phone, "01700000000")

    def test_enroll_alias_url_also_works(self):
        r = self.client.post(reverse("courses:enroll", args=["test-course"]),
                             {"name": "Bo", "email": "bo@example.com", "phone": "01800000000"},
                             REMOTE_ADDR="127.0.0.12")
        self.assertEqual(r.status_code, 302)
        self.assertTrue(EnrollmentRequest.objects.filter(email="bo@example.com").exists())

    def test_duplicate_pending_request_blocked(self):
        self._post()
        r = self._post()
        self.assertEqual(r.status_code, 302)
        self.assertEqual(
            EnrollmentRequest.objects.filter(course=self.course, email="ana@example.com").count(), 1)

    def test_seat_limit_blocks_request(self):
        self.course.seats = 1
        self.course.save()
        EnrollmentRequest.objects.create(
            name="First", email="first@example.com", phone="01",
            course=self.course, status=EnrollmentRequest.STATUS_CONFIRMED)
        r = self._post(ip="127.0.0.13")
        self.assertFalse(EnrollmentRequest.objects.filter(email="ana@example.com").exists())

    def test_enrollment_rate_limit(self):
        # 6 rapid enrollment posts from one IP: the 6th must be 429.
        for i in range(6):
            r = self.client.post(
                reverse("courses:detail", args=["test-course"]),
                {"name": "Spam", "email": f"spam{i}@example.com", "phone": "01"},
                REMOTE_ADDR="127.0.0.14")
        self.assertEqual(r.status_code, 429)
