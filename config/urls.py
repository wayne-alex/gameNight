from django.contrib import admin
from django.contrib.admin.views.decorators import staff_member_required
from django.urls import path
from django.views.generic import TemplateView

from entry import views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", views.join, name="join"),
    path("another/", views.another, name="another"),
    path("qr/", views.qr_screen, name="qr"),
    path("tv/", views.tv, name="tv"),
    path("karaoke/", views.karaoke, name="karaoke"),
    path("panel/", views.panel, name="panel"),
    path("judge/", views.console, name="judge"),
    path("host/", views.console, name="host"),
    path(
        "hub/",
        staff_member_required(TemplateView.as_view(template_name="entry/hub.html")),
        name="hub",
    ),
]
