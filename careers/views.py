"""Careers list (only live openings) + detail with apply form."""
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from django_ratelimit.decorators import ratelimit

from .forms import JobApplicationForm
from .models import JobApplication, JobOpening


def job_list(request):
    jobs = [j for j in JobOpening.objects.all() if j.is_live]
    return render(request, "careers/list.html", {"jobs": jobs})


@ratelimit(key="ip", rate="5/h", method="POST", block=False)
def job_detail(request, slug):
    job = get_object_or_404(JobOpening, slug=slug)
    if not job.is_live:
        return render(request, "careers/closed.html", {"job": job}, status=410)
    if request.method == "POST":
        if getattr(request, "limited", False):
            messages.error(request, "Too many applications. Please wait a while and try again.")
            return render(request, "careers/detail.html",
                          {"job": job, "form": JobApplicationForm()}, status=429)
        form = JobApplicationForm(request.POST)
        if form.is_valid():
            app = form.save(commit=False)
            app.job = job
            app.status = JobApplication.STATUS_PENDING
            app.save()
            messages.success(request, "Application received! The team will contact shortlisted candidates.")
            return redirect("careers:detail", slug=slug)
    else:
        form = JobApplicationForm()
    return render(request, "careers/detail.html", {"job": job, "form": form})
