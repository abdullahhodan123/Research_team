from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from careers.models import JobOpening
from courses.models import Course
from programmes.models import Programme
from research.models import Project, Publication
from services.models import Service
from tools.models import Tool
from .models import Branch, NewsPost


class StaticSitemap(Sitemap):
    def items(self):
        return ["core:home", "core:about", "research:areas", "research:publications",
                "research:team", "courses:list", "services:list", "tools:list",
                "programmes:list", "careers:list", "core:branch_list",
                "core:news_list", "core:contact", "core:faq", "core:privacy",
                "core:terms", "core:search"]

    def location(self, item):
        return reverse(item)


class CourseSitemap(Sitemap):
    def items(self):
        return Course.objects.filter(is_published=True)

    def location(self, item):
        return item.get_absolute_url()


class ProjectSitemap(Sitemap):
    def items(self):
        return Project.objects.all()

    def location(self, item):
        return item.get_absolute_url()


class NewsSitemap(Sitemap):
    def items(self):
        return NewsPost.objects.filter(is_published=True)

    def location(self, item):
        return item.get_absolute_url()


class ServiceSitemap(Sitemap):
    def items(self):
        return Service.objects.filter(is_published=True)

    def location(self, item):
        return item.get_absolute_url()


class ToolSitemap(Sitemap):
    def items(self):
        return Tool.objects.filter(is_published=True)

    def location(self, item):
        return item.get_absolute_url()


class ProgrammeSitemap(Sitemap):
    def items(self):
        return Programme.objects.filter(is_published=True)

    def location(self, item):
        return item.get_absolute_url()


class BranchSitemap(Sitemap):
    def items(self):
        return Branch.objects.all()

    def location(self, item):
        return item.get_absolute_url()


class CareerSitemap(Sitemap):
    def items(self):
        return [j for j in JobOpening.objects.all() if j.is_live]

    def location(self, item):
        return item.get_absolute_url()
