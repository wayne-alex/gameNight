from django.db import models


class Game(models.Model):
    name = models.CharField(max_length=50, unique=True)
    duration = models.PositiveIntegerField(default=30)
    secret = models.BooleanField(default=False)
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


class Card(models.Model):
    game = models.ForeignKey(Game, on_delete=models.CASCADE, related_name="cards")
    text = models.CharField(max_length=240)
    answer = models.CharField(max_length=240, blank=True)
    used = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.game.name}: {self.text}"


class ScoreEvent(models.Model):
    team = models.ForeignKey(Team, on_delete=models.CASCADE)
    game = models.CharField(max_length=50, blank=True)
    points = models.IntegerField()
    created = models.DateTimeField(auto_now_add=True)


AWARDS = {"singer": "Best singer", "actor": "Best actor", "funny": "Funniest moment"}


class Vote(models.Model):
    category = models.CharField(max_length=10)
    voter = models.ForeignKey(Player, on_delete=models.CASCADE, related_name="votes")
    choice = models.ForeignKey(Player, on_delete=models.CASCADE, related_name="received")

    class Meta:
        unique_together = ("category", "voter")


class Wish(models.Model):
    player = models.ForeignKey(Player, on_delete=models.CASCADE)
    text = models.CharField(max_length=140)
    approved = models.BooleanField(default=False)
