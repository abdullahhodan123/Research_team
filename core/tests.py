"""v2 tests: NO user-facing auth exists anymore.

Only Admin (superuser, /admin/) + normal visitor. Enrollment is a
no-login form on the course detail page. These tests assert the
removed URLs are gone (404), enrollment works without login, and the
home stats are live DB counts.
"""
from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from courses.models import Course
from research.models import Project, Publication, ResearchArea, TeamMember


def seed_minimal():
    area, _ = ResearchArea.objects.get_or_create(slug="genomics", defaults={"name": "Genomics"})
    member, _ = TeamMember.objects.get_or_create(name="Test Instructor", defaults={"role": "Trainer", "email": "t@example.com"})
    course, _ = Course.objects.get_or_create(
        slug="test-course",
        defaults={"name": "Test Course", "course_type": "self-paced", "level": "beginner",
                  "price_bdt": 1000, "duration_weeks": 4, "duration_hours": 10,
                  "total_videos": 5, "total_lessons": 6, "seats": 2,
                  "instructor": member, "description": "Test description."},
    )
    return course


class PublicPagesTests(TestCase):
    def setUp(self):
        self.course = seed_minimal()

    def test_home_200(self):
        self.assertEqual(self.client.get(reverse("core:home")).status_code, 200)

    def test_about_200(self):
        self.assertEqual(self.client.get(reverse("core:about")).status_code, 200)

    def test_research_list_200(self):
        self.assertEqual(self.client.get(reverse("research:areas")).status_code, 200)

    def test_publications_200(self):
        self.assertEqual(self.client.get(reverse("research:publications")).status_code, 200)

    def test_team_200(self):
        self.assertEqual(self.client.get(reverse("research:team")).status_code, 200)

    def test_course_list_200(self):
        r = self.client.get(reverse("courses:list"))
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "Test Course")

    def test_course_list_filter_by_type(self):
        r = self.client.get(reverse("courses:list") + "?type=online-live")
        self.assertEqual(r.status_code, 200)
        self.assertNotContains(r, "Test Course")

    def test_course_detail_200_and_has_enroll_form(self):
        r = self.client.get(reverse("courses:detail", args=["test-course"]))
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "1000")
        self.assertContains(r, "Request enrollment")
        self.assertContains(r, 'name="name"')
        self.assertContains(r, 'name="email"')
        self.assertContains(r, 'name="phone"')

    def test_news_faq_privacy_terms_200(self):
        for name in ("core:news_list", "core:faq", "core:privacy", "core:terms"):
            self.assertEqual(self.client.get(reverse(name)).status_code, 200, name)

    def test_contact_page_and_save(self):
        r = self.client.post(reverse("core:contact"), {
            "name": "Tester", "email": "tester@example.com",
            "subject": "Hi", "message": "Hello team."})
        self.assertEqual(r.status_code, 302)
        from core.models import ContactMessage
        self.assertEqual(ContactMessage.objects.filter(email="tester@example.com").count(), 1)

    def test_sitemap_and_robots_200(self):
        self.assertEqual(self.client.get("/sitemap.xml").status_code, 200)
        self.assertEqual(self.client.get("/robots.txt").status_code, 200)

    def test_contact_rate_limit_present(self):
        # 6 rapid contact posts from one IP: the 6th must be rate-limited (429).
        from django.core.cache import cache
        cache.clear()
        for i in range(6):
            r = self.client.post(reverse("core:contact"), {
                "name": "Spam", "email": f"s{i}@example.com",
                "subject": "x", "message": "spam message"}, REMOTE_ADDR="127.0.0.2")
        self.assertEqual(r.status_code, 429)


class RemovedAuthUrlsTests(TestCase):
    """v2 removed all user-facing auth: these URLs must not exist."""

    def test_user_auth_urls_are_gone(self):
        for url in ("/accounts/login/", "/accounts/register/", "/accounts/logout/",
                    "/accounts/profile/", "/accounts/dashboard/", "/dashboard/",
                    "/courses/my-courses/"):
            self.assertEqual(self.client.get(url).status_code, 404, url)

    def test_admin_login_still_exists(self):
        # The ONLY login is Django admin.
        self.assertEqual(self.client.get("/admin/login/").status_code, 200)


class LiveStatsTests(TestCase):
    def test_home_stats_are_live_db_counts(self):
        area = ResearchArea.objects.create(slug="a", name="Area")
        for i in range(3):
            Project.objects.create(title=f"P{i}", slug=f"p{i}", area=area, summary="s")
        for i in range(5):
            Publication.objects.create(title=f"Pub{i}", authors="A", journal="J", year=2025)
        seed_minimal()
        Course.objects.create(slug="c2", name="Second Course", price_bdt=500, description="d")
        TeamMember.objects.create(name="Second Member", role="R")
        r = self.client.get(reverse("core:home"))
        self.assertEqual(r.status_code, 200)
        # Stats render as data-target="<live count>" on the counter spans.
        self.assertContains(r, 'data-target="3"')  # 3 projects
        self.assertContains(r, 'data-target="5"')  # 5 publications
        self.assertContains(r, 'data-target="2"')  # 2 courses
        self.assertNotContains(r, "Learners Trained")


class AdminLoginTests(TestCase):
    def test_admin_login_and_admin_page(self):
        User.objects.create_superuser("admin", "a@example.com", "admin1234")
        self.assertTrue(self.client.login(username="admin", password="admin1234"))
        r = self.client.get("/admin/")
        self.assertEqual(r.status_code, 200)


class V3SearchBranchVideoTests(TestCase):
    """v3: site search, branches, home video section, navbar, sitemap."""

    def test_site_search_groups_results(self):
        from research.models import Publication
        Publication.objects.create(title="Searchable Pub Title", authors="A. Searcher", journal="J", year=2025)
        r = self.client.get(reverse("core:search") + "?q=Searchable")
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "Searchable Pub Title")
        r = self.client.get(reverse("core:search") + "?q=zzzz-no-match")
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "No results found")

    def test_site_search_finds_service_and_course(self):
        from services.tests import seed_service
        seed_service()
        seed_minimal()
        r = self.client.get(reverse("core:search") + "?q=Test")
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "Test Docking Service")
        self.assertContains(r, "Test Course")

    def test_branches_list_and_detail(self):
        from core.models import Branch
        Branch.objects.create(slug="dhaka-test", name="Dhaka Test Branch",
                              city="Dhaka", address="Sample address, Dhaka")
        r = self.client.get(reverse("core:branch_list"))
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "Dhaka Test Branch")
        r = self.client.get(reverse("core:branch_detail", args=["dhaka-test"]))
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "Sample address, Dhaka")

    def test_home_has_video_section_and_whatsapp_button(self):
        r = self.client.get(reverse("core:home"))
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "youtube.com/embed/bkNKWxvUO9k")
        self.assertContains(r, 'loading="lazy"')
        self.assertContains(r, "Team video — coming soon")
        self.assertContains(r, "whatsapp-float")
        # WhatsApp-style button links to /contact/, never a fake number.
        self.assertContains(r, 'href="/contact/"')
        self.assertNotContains(r, "wa.me")

    def test_navbar_has_all_sections_and_search_box(self):
        r = self.client.get(reverse("core:home"))
        for label in ("Services", "Tools", "Programmes", "Branches", "Careers"):
            self.assertContains(r, label)
        self.assertContains(r, 'action="/search/"')
        self.assertContains(r, 'name="q"')

    def test_sitemap_includes_new_sections(self):
        from services.tests import seed_service
        from tools.tests import seed_tool
        from programmes.tests import seed_programme
        from careers.tests import seed_job
        seed_service()
        seed_tool()
        seed_programme()
        seed_job()
        r = self.client.get("/sitemap.xml")
        self.assertEqual(r.status_code, 200)
        for url in ("/services/", "/services/test-docking/", "/tools/",
                    "/tools/test-dock-tool/", "/programmes/",
                    "/programmes/test-cadd/", "/careers/",
                    "/careers/test-job/"):
            self.assertContains(r, url)

    def test_no_template_comment_leaks_into_html(self):
        # Django {# #} comments must be single-line; a multi-line one
        # renders literally. Guard against that regression.
        r = self.client.get(reverse("core:home"))
        self.assertNotContains(r, "{#")
        self.assertNotContains(r, "Floating contact button")
