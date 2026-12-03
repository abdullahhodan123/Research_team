from django.urls import path
from . import views

app_name = "research"
urlpatterns = [
    path("", views.research_list, name="areas"),
    path("projects/<slug:slug>/", views.project_detail, name="project_detail"),
    path("publications/", views.publications, name="publications"),
    path("team/", views.team, name="team"),
]
