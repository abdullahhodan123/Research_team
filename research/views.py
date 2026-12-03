"""Research views: areas/projects, publications, team."""
from django.shortcuts import get_object_or_404, render

from .models import Project, Publication, ResearchArea, TeamMember


def research_list(request):
    area_slug = request.GET.get("area", "")
    status = request.GET.get("status", "")
    projects = Project.objects.all()
    if area_slug:
        projects = projects.filter(area__slug=area_slug)
    if status in ("ongoing", "completed"):
        projects = projects.filter(status=status)
    return render(request, "research/research_list.html", {
        "projects": projects,
        "areas": ResearchArea.objects.all(),
        "selected_area": area_slug,
        "selected_status": status,
    })


def project_detail(request, slug):
    project = get_object_or_404(Project, slug=slug)
    others = Project.objects.exclude(pk=project.pk)[:3]
    return render(request, "research/project_detail.html", {"project": project, "others": others})


def publications(request):
    year = request.GET.get("year", "")
    pub_type = request.GET.get("type", "")
    pubs = Publication.objects.all()
    if year.isdigit():
        pubs = pubs.filter(year=int(year))
    if pub_type in dict(Publication.TYPE_CHOICES):
        pubs = pubs.filter(pub_type=pub_type)
    years = Publication.objects.values_list("year", flat=True).distinct().order_by("-year")
    return render(request, "research/publications.html", {
        "publications": pubs, "years": years,
        "selected_year": year, "selected_type": pub_type,
    })


def team(request):
    return render(request, "research/team.html", {
        "members": TeamMember.objects.filter(is_active=True),
    })
