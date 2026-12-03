"""v4 CMS tests: the SiteSettings singleton makes the whole site dynamic.

Admin + visitor only (no user-facing auth). Every assertion here is
about the admin-editable site: hero, logo, footer, sections, and that
every content model is registered in admin.
"""
import tempfile

from django.contrib import admin
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import RequestFactory, TestCase, override_settings
from django.urls import reverse

from careers.models import JobApplication, JobOpening
from core.models import Branch, ContactMessage, FAQ, NewsPost
from courses.models import Course, CourseModule, EnrollmentRequest
from programmes.models import Programme, ProgrammeApplication
from research.models import Project, Publication, ResearchArea, TeamMember
from services.models import Service, ServiceCategory, ServiceRequest
from tools.models import Tool, ToolRequest

from .admin import SiteSettingsAdmin
from .models import SiteSettings

# A 1x1 transparent PNG (valid bytes, tiny).
TINY_PNG = (
    b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01"
    b"\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\x00\x00\x00\nIDATx\x9cc\x00"
    b"\x01\x00\x00\x05\x00\x01\r\n-\xb4\x00\x00\x00\x00IEND\xaeB`\x82"
)

ALL_CONTENT_MODELS = [
    SiteSettings, Branch, ContactMessage, FAQ, NewsPost,
    Course, CourseModule, EnrollmentRequest,
    Programme, ProgrammeApplication,
    ResearchArea, TeamMember, Project, Publication,
    ServiceCategory, Service, ServiceRequest,
    Tool, ToolRequest,
    JobOpening, JobApplication,
]


class SingletonTests(TestCase):
    def test_second_row_cannot_be_created(self):
        SiteSettings(site_name="First").save()
        SiteSettings(site_name="Second").save()
        self.assertEqual(SiteSettings.objects.count(), 1)
        self.assertEqual(SiteSettings.get_settings().site_name, "Second")

    def test_get_settings_creates_row_with_v3_defaults(self):
        settings = SiteSettings.get_settings()
        self.assertEqual(settings.site_name, "Research Team")
        self.assertEqual(settings.hero_video_url,
                         "https://www.youtube.com/embed/bkNKWxvUO9k")
        self.assertEqual(settings.hero_primary_button_url, "/courses/")

    def test_admin_add_hidden_once_row_exists(self):
        factory = RequestFactory()
        request = factory.get("/admin/cms/sitesettings/add/")
        request.user = User.objects.create_superuser(
            "admin", "a@example.com", "admin1234")
        model_admin = SiteSettingsAdmin(SiteSettings, admin.site)
        SiteSettings.objects.all().delete()
        self.assertTrue(model_admin.has_add_permission(request))
        SiteSettings.get_settings()
        self.assertFalse(model_admin.has_add_permission(request))
        self.assertFalse(model_admin.has_delete_permission(request))


class DynamicRenderingTests(TestCase):
    def setUp(self):
        self.settings = SiteSettings.get_settings()

    def test_settings_in_context_on_every_page(self):
        for url in [reverse("core:home"), reverse("courses:list"),
                    reverse("core:contact")]:
            r = self.client.get(url)
            self.assertEqual(r.status_code, 200)
            self.assertIn("site_settings", r.context)
            self.assertEqual(r.context["site_settings"].site_name,
                             "Research Team")

    def test_hero_title_change_shows_on_home(self):
        self.settings.hero_title = "Brand New Hero Title"
        self.settings.save()
        r = self.client.get(reverse("core:home"))
        self.assertContains(r, "Brand New Hero Title")
        self.assertNotContains(r, "1st Bioinformatics")

    def test_footer_change_shows_on_every_page(self):
        self.settings.footer_copyright = "Custom Footer Text XYZ"
        self.settings.save()
        for url in [reverse("core:home"), reverse("courses:list"),
                    reverse("core:contact"), reverse("core:about")]:
            self.assertContains(self.client.get(url), "Custom Footer Text XYZ")

    def test_blank_hero_field_falls_back_to_default(self):
        self.settings.hero_title = ""
        self.settings.save()
        r = self.client.get(reverse("core:home"))
        self.assertContains(r, "1st Bioinformatics")

    def test_section_title_change_shows_on_home(self):
        self.settings.courses_section_title = "Our Amazing Courses XYZ"
        self.settings.join_title = "Come Join Us XYZ"
        self.settings.save()
        r = self.client.get(reverse("core:home"))
        self.assertContains(r, "Our Amazing Courses XYZ")
        self.assertContains(r, "Come Join Us XYZ")

    def test_video_url_change_shows_on_home(self):
        self.settings.hero_video_url = "https://www.youtube.com/embed/changed123"
        self.settings.save()
        r = self.client.get(reverse("core:home"))
        self.assertContains(r, "youtube.com/embed/changed123")

    def test_whatsapp_blank_links_to_contact(self):
        r = self.client.get(reverse("core:home"))
        self.assertContains(r, 'href="/contact/"')

    def test_whatsapp_number_links_to_wa_me(self):
        self.settings.whatsapp_number = "+880 1712-345678"
        self.settings.save()
        r = self.client.get(reverse("core:home"))
        self.assertContains(r, "https://wa.me/8801712345678")

    def test_site_name_change_shows_in_navbar_title_and_footer(self):
        self.settings.site_name = "Test Team XYZ"
        self.settings.save()
        r = self.client.get(reverse("core:home"))
        self.assertContains(r, "Test Team XYZ")

    def test_mission_vision_change_shows_on_about(self):
        self.settings.mission_text = "Our brand new mission XYZ"
        self.settings.vision_text = "Our brand new vision XYZ"
        self.settings.save()
        r = self.client.get(reverse("core:about"))
        self.assertContains(r, "Our brand new mission XYZ")
        self.assertContains(r, "Our brand new vision XYZ")


class LogoUploadTests(TestCase):
    def test_png_logo_accepted(self):
        settings = SiteSettings.get_settings()
        settings.logo = SimpleUploadedFile("logo.png", TINY_PNG, "image/png")
        settings.full_clean()  # must not raise

    def test_svg_logo_accepted(self):
        settings = SiteSettings.get_settings()
        settings.logo = SimpleUploadedFile("logo.svg", b"<svg></svg>", "image/svg+xml")
        settings.full_clean()  # must not raise

    def test_non_image_rejected(self):
        settings = SiteSettings.get_settings()
        settings.logo = SimpleUploadedFile("evil.txt", b"not an image", "text/plain")
        with self.assertRaises(ValidationError):
            settings.full_clean()

    def test_oversized_logo_rejected(self):
        settings = SiteSettings.get_settings()
        big = b"\x00" * (2 * 1024 * 1024 + 1)
        settings.logo = SimpleUploadedFile("big.png", big, "image/png")
        with self.assertRaises(ValidationError):
            settings.full_clean()

    def test_uploaded_logo_renders_in_navbar(self):
        with tempfile.TemporaryDirectory() as tmp:
            with override_settings(MEDIA_ROOT=tmp):
                settings = SiteSettings.get_settings()
                settings.logo.save(
                    "logo.png",
                    SimpleUploadedFile("logo.png", TINY_PNG, "image/png"),
                    save=True,
                )
                r = self.client.get(reverse("core:home"))
                self.assertContains(r, 'class="brand__logo"')
                self.assertContains(r, "/media/logos/logo.png")

    def test_no_logo_falls_back_to_text_brand(self):
        r = self.client.get(reverse("core:home"))
        self.assertNotContains(r, 'class="brand__logo"')
        self.assertContains(r, "Research Team")


class AdminAccessTests(TestCase):
    def test_every_content_model_registered_in_admin(self):
        for model in ALL_CONTENT_MODELS:
            self.assertIn(model, admin.site._registry,
                          f"{model.__name__} is not registered in admin")

    def test_admin_change_page_requires_staff_login(self):
        url = "/admin/cms/sitesettings/"
        r = self.client.get(url)
        self.assertEqual(r.status_code, 302)
        self.assertIn("/admin/login/", r["Location"])

    def test_admin_change_page_loads_for_superuser(self):
        user = User.objects.create_superuser(
            "admin", "a@example.com", "admin1234")
        self.client.force_login(user)
        SiteSettings.get_settings()
        r = self.client.get("/admin/cms/sitesettings/1/change/")
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "Hero (home page top)")
        self.assertContains(r, "Brand &amp; logo")
