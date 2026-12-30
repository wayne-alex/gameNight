from django.contrib import admin
from django.urls import path

from entry import views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", views.join, name="join"),
    path("guest/", views.guest, name="guest"),
    path("export/", views.export, name="export"),
    path("buzz/", views.buzz, name="buzz"),
    path("another/", views.another, name="another"),
    path("qr/", views.qr_screen, name="qr"),
    path("qr.png", views.qr_png, name="qr_png"),
    path("tv/", views.tv, name="tv"),
    path("panel/", views.panel, name="panel"),
    path("judge/", views.console, name="judge"),
    path("host/", views.console, name="host"),
    path("hub/", views.hub, name="hub"),
    path("logout/", views.logout_view, name="logout"),
]
