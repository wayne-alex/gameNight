from django.contrib import admin

from .models import Card, Game, Player, ScoreEvent, Team

admin.site.register([Team, Player, Game, Card, ScoreEvent])
