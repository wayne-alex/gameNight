import math
from django.db import models
from django.utils import timezone


class Game(models.Model):
    name = models.CharField(max_length=50, unique=True)
    duration = models.PositiveIntegerField(default=30)
    secret = models.BooleanField(default=False)  # Hide prompt on TV ("Watch your player!")
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "name"]

    def __str__(self):
        return self.name


class Team(models.Model):
    name = models.CharField(max_length=30, unique=True)
    color = models.CharField(max_length=7, default="#38bdf8")
    score = models.IntegerField(default=0)

    class Meta:
        ordering = ["-score", "name"]

    def __str__(self):
        return self.name


class Player(models.Model):
    name = models.CharField(max_length=50)
    team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name="players")
    joined = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.team})"


class Karaoke(models.Model):
    team = models.ForeignKey(Team, on_delete=models.CASCADE)
    scores = models.JSONField(default=dict)
    done = models.BooleanField(default=False)
    ends = models.DateTimeField(null=True)

    @property
    def left(self):
        if not self.ends:
            return 0
        return max(0, math.ceil((self.ends - timezone.now()).total_seconds()))

    @property
    def average(self):
        vals = [v for v in (self.scores or {}).values() if isinstance(v, (int, float))]
        return round(sum(vals) / len(vals), 1) if vals else 0


class Card(models.Model):
    game = models.ForeignKey(Game, on_delete=models.CASCADE, related_name="cards")
    text = models.CharField(max_length=240)
    answer = models.CharField(max_length=240, blank=True)
    used = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.game.name}: {self.text}"