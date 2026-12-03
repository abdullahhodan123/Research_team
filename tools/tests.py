"""v3 tools tests: list/detail + access request, no fake download."""
from django.core.cache import cache
from django.test import TestCase
from django.urls import reverse

from .models import Tool, ToolRequest


def seed_tool():
    tool, _ = Tool.objects.get_or_create(
        slug="test-dock-tool",
        defaults={"name": "Test Dock Tool", "version": "1.3.2",
                  "category": "Docking", "description": "Sample docking tool.",
                  "features": "Five engines\nWindows",
                  "platform": "Windows", "how_to": "Request access.",
                  "status": Tool.STATUS_DOWNLOAD_SAMPLE, "is_published": True})
    return tool


class ToolTests(TestCase):
    def test_list_and_detail_200(self):
        seed_tool()
        r = self.client.get(reverse("tools:list"))
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "Test Dock Tool")
        r = self.client.get(reverse("tools:detail", args=["test-dock-tool"]))
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "1.3.2")
        self.assertContains(r, "Five engines")
        self.assertContains(r, "Request Access")
        # No fake download button: no href that pretends to download.
        self.assertNotContains(r, "Download now")
        self.assertNotContains(r, "Live Demo")

    def test_access_request_saves_and_rate_limited(self):
        cache.clear()
        tool = seed_tool()
        r = self.client.post(reverse("tools:detail", args=["test-dock-tool"]), {
            "name": "Ana", "email": "ana@example.com", "phone": "01700000000",
            "message": "For my thesis."}, REMOTE_ADDR="127.0.0.31")
        self.assertEqual(r.status_code, 302)
        self.assertTrue(ToolRequest.objects.filter(tool=tool, email="ana@example.com").exists())
        for i in range(6):
            r = self.client.post(reverse("tools:detail", args=["test-dock-tool"]), {
                "name": "Spam", "email": f"s{i}@example.com", "phone": "01",
                "message": "spam"}, REMOTE_ADDR="127.0.0.32")
        self.assertEqual(r.status_code, 429)
