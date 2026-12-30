from django.contrib import admin
from django.urls import path

from entry import views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", views.join, name="join"),
    path("qr/", views.qr_screen, name="qr"),
    path("qr.png", views.qr_png, name="qr_png"),
    path("tv/", views.tv, name="tv"),
    path("dj/", views.dj_guest, name="dj_guest"),
    path("karaoke/", views.karaoke_view, name="karaoke"),
    path("panel/", views.panel, name="panel"),
    path("judge/", views.console, name="judge"),
    path("host/", views.console, name="host"),
    path("hub/", views.hub, name="hub"),
    path("logout/", views.logout_view, name="logout"),
]