from django.db import models

class Team(models.Model):
    name = models.CharField(max_length=30, unique=True)
    color = models.CharField(max_length=7, default="#e63946")
    score = models.IntegerField(default=0)

    def __str__(self):
        return self.name

class Player(models.Model):
    name = models.CharField(max_length=50)
    team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name="players")
    joined = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.team})"

import math
from django.utils import timezone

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
        s = self.scores.values()
        return round(sum(s) / len(s), 1) if s else 0

class Card(models.Model):
    game = models.CharField(max_length=30)
    text = models.CharField(max_length=200)
    answer = models.CharField(max_length=200, blank=True)
    used = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.game}: {self.text}"