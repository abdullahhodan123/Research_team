"""Tool list/detail + access request form (no login, rate-limited).

No fake download: the detail page only offers 'Request access' (saved
to DB) or, for sample-download tools, a clearly-labelled sample note.
"""
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from django_ratelimit.decorators import ratelimit

from .forms import ToolRequestForm
from .models import Tool


def tool_list(request):
    return render(request, "tools/list.html", {
        "tools": Tool.objects.filter(is_published=True),
    })


@ratelimit(key="ip", rate="5/h", method="POST", block=False)
def tool_detail(request, slug):
    tool = get_object_or_404(Tool, slug=slug, is_published=True)
    if request.method == "POST":
        if getattr(request, "limited", False):
            messages.error(request, "Too many access requests. Please wait a while and try again.")
            return render(request, "tools/detail.html",
                          {"tool": tool, "form": ToolRequestForm()}, status=429)
        form = ToolRequestForm(request.POST)
        if form.is_valid():
            req = form.save(commit=False)
            req.tool = tool
            req.save()
            messages.success(request, "Access request received! The team will contact you about this tool.")
            return redirect("tools:detail", slug=slug)
    else:
        form = ToolRequestForm()
    return render(request, "tools/detail.html", {"tool": tool, "form": form})
