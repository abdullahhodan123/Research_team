"""Core views: home, about, contact, news, FAQ, privacy, terms,
branches, site search, 403/404."""
from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from django_ratelimit.decorators import ratelimit

from courses.models import Course
from research.models import Project, Publication, ResearchArea, TeamMember
from services.models import Service
from tools.models import Tool

from .forms import ContactForm
from .models import Branch, FAQ, NewsPost


def home(request):
    lead = TeamMember.objects.filter(is_lead=True, is_active=True).first()
    return render(request, "core/home.html", {
        "areas": ResearchArea.objects.all()[:6],
        "featured_courses": Course.objects.filter(is_published=True)[:3],
        "featured_projects": Project.objects.filter(is_featured=True)[:3],
        "latest_publications": Publication.objects.all()[:3],
        "team": TeamMember.objects.filter(is_active=True)[:4],
        "latest_news": NewsPost.objects.filter(is_published=True)[:3],
        "lead": lead,
        "stats": [
            {"value": Project.objects.count(), "suffix": "", "label": "Research Projects"},
            {"value": Publication.objects.count(), "suffix": "", "label": "Publications"},
            {"value": Course.objects.filter(is_published=True).count(), "suffix": "", "label": "Courses Offered"},
            {"value": TeamMember.objects.filter(is_active=True).count(), "suffix": "", "label": "Team Members"},
        ],
    })


def about(request):
    lead = TeamMember.objects.filter(is_lead=True, is_active=True).first()
    team = TeamMember.objects.filter(is_active=True)
    if lead:
        team = team.exclude(pk=lead.pk)
    return render(request, "core/about.html", {
        "lead": lead,
        "team": team,
        "values": [
            ("Scientific Rigour", "Reproducible methods, versioned code and honest reporting on every analysis."),
            ("Open Science", "We share methods, data and teaching material wherever we can."),
            ("Accessibility", "Making modern science simple, practical and accessible for learners in Bangladesh and beyond."),
            ("Collaboration", "We work beside researchers, clinicians and students — not just for them."),
        ],
    })


@ratelimit(key="ip", rate="5/h", method="POST", block=False)
def contact(request):
    if request.method == "POST":
        if getattr(request, "limited", False):
            messages.error(request, "Too many messages sent. Please wait a while and try again.")
            return render(request, "core/contact.html", {"form": ContactForm()}, status=429)
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Thank you! Your message has been received. We will reply within 2 working days.")
            return redirect("core:contact")
    else:
        form = ContactForm()
    return render(request, "core/contact.html", {"form": form})


def news_list(request):
    return render(request, "core/news_list.html", {
        "posts": NewsPost.objects.filter(is_published=True),
    })


def news_detail(request, slug):
    post = get_object_or_404(NewsPost, slug=slug, is_published=True)
    others = NewsPost.objects.filter(is_published=True).exclude(pk=post.pk)[:3]
    return render(request, "core/news_detail.html", {"post": post, "others": others})


def faq(request):
    return render(request, "core/faq.html", {"faqs": FAQ.objects.all()})


def site_search(request):
    """One search box (in the navbar): searches services, courses,
    projects, publications and team members by name/title, grouped."""
    q = request.GET.get("q", "").strip()
    results = {"services": [], "courses": [], "projects": [],
               "publications": [], "team": []}
    if q:
        results["services"] = Service.objects.filter(
            Q(name__icontains=q) | Q(short_description__icontains=q),
            is_published=True)[:10]
        results["courses"] = Course.objects.filter(
            Q(name__icontains=q) | Q(description__icontains=q),
            is_published=True)[:10]
        results["projects"] = Project.objects.filter(
            Q(title__icontains=q) | Q(summary__icontains=q))[:10]
        results["publications"] = Publication.objects.filter(
            Q(title__icontains=q) | Q(authors__icontains=q))[:10]
        results["team"] = TeamMember.objects.filter(
            Q(name__icontains=q) | Q(role__icontains=q) | Q(expertise__icontains=q),
            is_active=True)[:10]
    results["total"] = sum(len(v) for v in results.values())
    return render(request, "core/search.html", {"q": q, **results})


def branch_list(request):
    return render(request, "core/branch_list.html", {
        "branches": Branch.objects.all(),
    })


def branch_detail(request, slug):
    branch = get_object_or_404(Branch, slug=slug)
    return render(request, "core/branch_detail.html", {
        "branch": branch,
        "others": Branch.objects.exclude(pk=branch.pk),
    })


def privacy(request):
    return render(request, "core/privacy.html")


def terms(request):
    return render(request, "core/terms.html")


def page_not_found(request, exception=None):
    return render(request, "404.html", status=404)


def permission_denied(request, exception=None):
    return render(request, "403.html", status=403)
