"""Programme list (grouped by kind) + detail with apply form."""
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from django_ratelimit.decorators import ratelimit

from .forms import ProgrammeApplicationForm
from .models import Programme, ProgrammeApplication


def programme_list(request):
    programmes = Programme.objects.filter(is_published=True)
    groups = []
    for kind, label in Programme.KIND_CHOICES:
        items = [p for p in programmes if p.kind == kind]
        if items:
            groups.append((label, items))
    return render(request, "programmes/list.html", {"groups": groups})


@ratelimit(key="ip", rate="5/h", method="POST", block=False)
def programme_detail(request, slug):
    programme = get_object_or_404(Programme, slug=slug, is_published=True)
    if request.method == "POST":
        if getattr(request, "limited", False):
            messages.error(request, "Too many applications. Please wait a while and try again.")
            return render(request, "programmes/detail.html",
                          {"programme": programme, "form": ProgrammeApplicationForm()}, status=429)
        form = ProgrammeApplicationForm(request.POST)
        if form.is_valid():
            app = form.save(commit=False)
            app.programme = programme
            app.status = ProgrammeApplication.STATUS_PENDING
            app.save()
            messages.success(request, "Application received! The team will contact you about next steps.")
            return redirect("programmes:detail", slug=slug)
    else:
        form = ProgrammeApplicationForm()
    return render(request, "programmes/detail.html", {"programme": programme, "form": form})
