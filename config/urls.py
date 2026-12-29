"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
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
    path("judge/", views.judge, name="judge"),
    path("karaoke/", views.karaoke, name="karaoke"),
    path("panel/", views.panel, name="panel"),
    path("host/", views.host, name="host"),
    path("hub/", staff_member_required(TemplateView.as_view(template_name="entry/hub.html"))),
]
