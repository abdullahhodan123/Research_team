"""Root URL configuration for the Research Team website.

There is NO user-facing auth: no register/login/dashboard/my-courses
URLs exist anywhere. The only login is Django admin at /admin/.
"""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.sitemaps.views import sitemap
from django.urls import include, path
from django.views.generic import TemplateView

from core.sitemaps import (BranchSitemap, CareerSitemap, CourseSitemap,
                           NewsSitemap, ProgrammeSitemap, ProjectSitemap,
                           ServiceSitemap, StaticSitemap, ToolSitemap)

sitemaps = {
    "static": StaticSitemap,
    "courses": CourseSitemap,
    "projects": ProjectSitemap,
    "news": NewsSitemap,
    "services": ServiceSitemap,
    "tools": ToolSitemap,
    "programmes": ProgrammeSitemap,
    "branches": BranchSitemap,
    "careers": CareerSitemap,
}

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("core.urls")),
    path("research/", include("research.urls")),
    path("courses/", include("courses.urls")),
    path("services/", include("services.urls")),
    path("tools/", include("tools.urls")),
    path("programmes/", include("programmes.urls")),
    path("careers/", include("careers.urls")),
    path("sitemap.xml", sitemap, {"sitemaps": sitemaps}, name="sitemap"),
    path("robots.txt", TemplateView.as_view(template_name="robots.txt", content_type="text/plain")),
]

handler404 = "core.views.page_not_found"
handler403 = "core.views.permission_denied"

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
