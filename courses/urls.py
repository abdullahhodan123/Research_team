from django.urls import path
from . import views

app_name = "courses"
urlpatterns = [
    path("", views.course_list, name="list"),
    path("<slug:slug>/", views.course_detail, name="detail"),
    # The enrollment form posts to the detail page itself; /enroll/ is
    # kept as an alias so the old form action still works.
    path("<slug:slug>/enroll/", views.course_detail, name="enroll"),
]
