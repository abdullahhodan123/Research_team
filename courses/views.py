"""Course views: list/detail with filters, and no-login enrollment.

Enrollment is a request form on the course detail page itself — no
account, no login. POST saves an EnrollmentRequest (PENDING); an admin
confirms it in /admin/ after manual/offline payment. A duplicate
PENDING request for the same email + course is blocked, full courses
refuse new requests, and enrollment posts are rate-limited (5/hour
per IP) so one client cannot flood the server.
"""
from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from django_ratelimit.decorators import ratelimit

from .forms import EnrollmentRequestForm
from .models import Course, EnrollmentRequest


def course_list(request):
    q = request.GET.get("q", "").strip()
    course_type = request.GET.get("type", "")
    level = request.GET.get("level", "")
    courses = Course.objects.filter(is_published=True)
    if q:
        courses = courses.filter(Q(name__icontains=q) | Q(description__icontains=q))
    if course_type in dict(Course.TYPE_CHOICES):
        courses = courses.filter(course_type=course_type)
    if level in dict(Course.LEVEL_CHOICES):
        courses = courses.filter(level=level)
    return render(request, "courses/list.html", {
        "courses": courses, "q": q,
        "selected_type": course_type, "selected_level": level,
    })


@ratelimit(key="ip", rate="5/h", method="POST", block=False)
def course_detail(request, slug):
    course = get_object_or_404(Course, slug=slug, is_published=True)
    if request.method == "POST":
        if getattr(request, "limited", False):
            messages.error(request, "Too many enrollment requests. Please wait a while and try again.")
            return render(request, "courses/detail.html", {
                "course": course, "modules": course.modules.all(),
                "form": EnrollmentRequestForm(),
            }, status=429)
        form = EnrollmentRequestForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data["email"]
            # Duplicate PENDING request for the same email + course: blocked.
            if EnrollmentRequest.objects.filter(
                course=course, email__iexact=email,
                status=EnrollmentRequest.STATUS_PENDING,
            ).exists():
                messages.info(request, "You already have a pending enrollment request for this course. The team will contact you soon — no need to send it again.")
                return redirect("courses:detail", slug=slug)
            if course.is_full:
                messages.error(request, "Sorry, this course is full — no seats left.")
                return redirect("courses:detail", slug=slug)
            enrollment = form.save(commit=False)
            enrollment.course = course
            enrollment.status = EnrollmentRequest.STATUS_PENDING
            enrollment.save()
            messages.success(request, "Enrollment request received! The team will contact you to confirm your enrollment after manual payment — no online payment is taken on this site.")
            return redirect("courses:detail", slug=slug)
    else:
        form = EnrollmentRequestForm()
    return render(request, "courses/detail.html", {
        "course": course, "modules": course.modules.all(), "form": form,
    })
