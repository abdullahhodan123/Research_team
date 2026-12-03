"""Service list/detail + quote request form (no login, rate-limited)."""
from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from django_ratelimit.decorators import ratelimit

from .forms import ServiceRequestForm
from .models import Service, ServiceCategory, ServiceRequest


def service_list(request):
    q = request.GET.get("q", "").strip()
    category = request.GET.get("category", "")
    services = Service.objects.filter(is_published=True).select_related("category")
    if q:
        services = services.filter(
            Q(name__icontains=q) | Q(short_description__icontains=q)
            | Q(description__icontains=q))
    if category:
        services = services.filter(category__slug=category)
    return render(request, "services/list.html", {
        "services": services, "q": q, "selected_category": category,
        "categories": ServiceCategory.objects.all(),
    })


@ratelimit(key="ip", rate="5/h", method="POST", block=False)
def service_detail(request, slug):
    service = get_object_or_404(Service, slug=slug, is_published=True)
    if request.method == "POST":
        if getattr(request, "limited", False):
            messages.error(request, "Too many quote requests. Please wait a while and try again.")
            return render(request, "services/detail.html",
                          {"service": service, "form": ServiceRequestForm()}, status=429)
        form = ServiceRequestForm(request.POST)
        if form.is_valid():
            req = form.save(commit=False)
            req.service = service
            req.save()
            messages.success(request, "Quote request received! The team will reply to your email with a quote.")
            return redirect("services:detail", slug=slug)
    else:
        form = ServiceRequestForm()
    return render(request, "services/detail.html", {"service": service, "form": form})
