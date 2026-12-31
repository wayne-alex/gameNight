import base64
import csv
import time
import io
import random
import threading

import qrcode
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth import logout
from django.db import transaction
from django.db.models import Count, F, Q
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from . import live
from .models import AWARDS, Card, Game, Player, ScoreEvent, Team, Vote, Wish


def _join_url(request):
    return request.build_absolute_uri(reverse("join"))


def _qr(request):
    buf = io.BytesIO()
    qrcode.make(_join_url(request)).save(buf, format="PNG")
    return buf.getvalue()


def qr_png(request):
    return HttpResponse(_qr(request), content_type="image/png")


def qr_screen(request):
    return render(request, "entry/qr.html", {
        "qr": base64.b64encode(_qr(request)).decode(),
        "url": _join_url(request),
        "teams": Team.objects.annotate(total=Count("players")).order_by("name"),
        "total_players": Player.objects.count(),
    })


def join(request):
    player = Player.objects.select_related("team").filter(id=request.session.get("player_id")).first()
    if request.method == "POST":
        name = (request.POST.get("name") or "").strip()[:45]
        if name and not player:
            with transaction.atomic():
                teams = list(Team.objects.annotate(n=Count("players")))
                if teams:
                    low = min(t.n for t in teams)
                    taken = Player.objects.filter(name__iexact=name).count()
                    if taken:
                        name = f"{name} {taken + 1}"
                    player = Player.objects.create(name=name, team=random.choice([t for t in teams if t.n == low]))
                    request.session["player_id"] = player.id
            live.broadcast()
        return redirect("join")
    squad = player.team.players.all() if player else []
    return render(request, "entry/join.html", {"player": player, "squad": squad})


def another(request):
    if request.method == "POST":
        request.session.pop("player_id", None)
    return redirect("join")


LOCK = threading.Lock()


def buzz(request):
    player = Player.objects.select_related("team").filter(id=request.session.get("player_id")).first()
    if request.method != "POST" or not player:
        return JsonResponse({"msg": "Join first"}, status=403)
    with LOCK:
        b = live.buzz()
        if live.get(f"early:{player.id}"):
            return JsonResponse({"msg": "Locked. Wait a moment."})
        if not b["open"]:
            live.put(f"early:{player.id}", True)
            live.cache.touch(f"gn:early:{player.id}", 3)
            return JsonResponse({"msg": "Too early! Locked for 3 seconds."})
        team = player.team
        if b["only"] and team.id not in b["only"]:
            return JsonResponse({"msg": "Sudden death: your team is not in it."})
        if team.id in b["tried"] or any(x["team_id"] == team.id for x in b["list"]):
            return JsonResponse({"msg": "Your team has already buzzed."})
        b["list"].append({"team_id": team.id, "team": team.name, "color": team.color, "player": player.name})
        live.put("buzz", b)
    live.broadcast()
    return JsonResponse({"msg": "Buzzed!"})


def guest(request):
    player = Player.objects.filter(id=request.session.get("player_id")).first()
    if request.method != "POST" or not player:
        return JsonResponse({"msg": "Join first"}, status=403)
    p = request.POST
    if p.get("kind") == "wish":
        text = p.get("text", "").strip()[:140]
        if not text:
            return JsonResponse({"msg": "Type a wish first"})
        if Wish.objects.filter(player=player).count() >= 3:
            return JsonResponse({"msg": "Three wishes is the limit"})
        Wish.objects.create(player=player, text=text)
        msg = "Sent for approval"
    else:
        choice = Player.objects.filter(name=p.get("name")).first()
        if not live.get("voting"):
            return JsonResponse({"msg": "Voting is closed"})
        if p.get("category") not in AWARDS or not choice or choice == player:
            return JsonResponse({"msg": "Pick another guest"})
        Vote.objects.update_or_create(voter=player, category=p["category"], defaults={"choice": choice})
        msg = "Vote saved"
    live.broadcast()
    return JsonResponse({"msg": msg})


@staff_member_required
def export(request):
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="game-night-results.csv"'
    response.write("\ufeff")
    out = csv.writer(response)

    def row(*cells):  # stop guest text running as a spreadsheet formula
        out.writerow(["'" + c if isinstance(c, str) and c[:1] in "=+-@" else c for c in cells])

    row("FINAL SCORES")
    for t in Team.objects.order_by("-score"):
        row(t.name, t.score)
    row()
    row("GUESTS", "TEAM")
    for p in Player.objects.select_related("team").order_by("team__name", "name"):
        row(p.name, p.team.name)
    row()
    row("AWARDS", "WINNER", "VOTES")
    for a in live.awards():
        row(a["title"], " & ".join(a["names"]), a["votes"])
    row()
    row("SCORE HISTORY")
    for e in ScoreEvent.objects.select_related("team").order_by("id"):
        row(e.team.name, e.points, e.game)
    row()
    row("WISHES")
    for w in Wish.objects.filter(approved=True).select_related("player"):
        row(w.player.name, w.text)
    return response


def tv(request):
    return render(request, "entry/tv.html")


@staff_member_required
def hub(request):
    return render(request, "entry/hub.html")


@staff_member_required
def console(request):
    games = list(Game.objects.order_by("order", "name"))
    game = next((g for g in games if g.id == live.get("game")), games[0] if games else None)
    card = Card.objects.filter(id=live.get("card"), game=game).first() if game else None

    if request.method != "POST":
        return render(request, "entry/console.html", {"games": games, "game": game, "card": card})

    action = request.POST.get("action")
    extra, msg = {}, "Done"
    if action in ("score", "next", "game"):
        live.put("buzz", None)
    if action in ("next", "game"):
        live.put("timer", None)
    if action == "wishes":
        return JsonResponse({"wishes": list(Wish.objects.filter(approved=False).values("id", "text", "player__name"))})

    if action == "score":
        team = get_object_or_404(Team, id=request.POST.get("team"))
        points = int(request.POST.get("points"))
        if points > 0 and live.get("double"):
            points *= 2
        with transaction.atomic():
            Team.objects.filter(id=team.id).update(score=F("score") + points)
            ScoreEvent.objects.create(team=team, points=points, game=game.name if game else "")
        extra["sound"], msg = ("correct" if points > 0 else "wrong"), f"{team.name} {points:+}"
    elif action == "undo":
        with transaction.atomic():
            last = ScoreEvent.objects.select_related("team").order_by("-id").first()
            if last:
                Team.objects.filter(id=last.team_id).update(score=F("score") - last.points)
                msg = f"Undone: {last.team.name} {last.points:+}"
                last.delete()
            else:
                msg = "Nothing to undo"
    elif action in ("open", "sudden"):
        only = None
        if action == "sudden":
            top = Team.objects.order_by("-score").values_list("score", flat=True).first()
            only = list(Team.objects.filter(score=top).values_list("id", flat=True))
        live.put("buzz", {"open": True, "list": [], "tried": [], "only": only})
    elif action == "clear":
        live.put("buzz", None)
    elif action == "miss":
        with LOCK:
            b = live.buzz()
            if b["list"]:
                b["tried"].append(b["list"].pop(0)["team_id"])
                live.put("buzz", b)
                extra["sound"] = "wrong"
    elif action == "message":
        live.put("message", request.POST.get("text", "").strip()[:120])
    elif action == "mute":
        live.put("mute", not live.get("mute", False))
    elif action == "confetti":
        extra["confetti"] = True
    elif action == "stop":
        live.put("timer", None)
    elif action == "sound":
        extra["sound"] = request.POST.get("sound")
    elif action == "mode":
        live.put("mode", request.POST.get("mode"))
    elif action == "game":
        game = get_object_or_404(Game, id=request.POST.get("id"))
        card = None
        live.put("game", game.id)
        live.put("card", None)
        live.put("stage", None)
        live.put("mode", "board")
    elif action == "next" and game:
        card = Card.objects.filter(game=game, used=False).order_by("?").first()
        if card:
            card.used = True
            card.save(update_fields=["used"])
            live.put("game", game.id)
            live.put("card", card.id)
            live.put("stage", {"id": card.id, "text": "Watch your player!" if game.secret else card.text, "answer": ""})
            live.put("mode", "stage")
        else:
            msg = "No cards left"
    elif action == "answer" and card:
        live.put("stage", {"id": card.id, "text": card.text, "answer": card.answer})
        live.put("mode", "stage")
    elif action == "timer" and game:
        try:
            seconds = int(request.POST.get("seconds") or game.duration)
        except ValueError:
            seconds = game.duration
        live.put("timer", time.time() + max(1, min(3600, seconds)))
    elif action in ("double", "voting"):
        live.put(action, not live.get(action, False))
    elif action in ("approve", "reject"):
        wish = Wish.objects.filter(id=request.POST.get("id"))
        wish.update(approved=True) if action == "approve" else wish.delete()
    elif action == "pick":
        team = get_object_or_404(Team, id=request.POST.get("id"))
        names = list(team.players.values_list("name", flat=True))
        done = live.get(f"picked:{team.id}", [])
        pool = [n for n in names if n not in done]
        if not pool:
            done, pool = [], names
        if pool:
            name = random.choice(pool)
            live.put(f"picked:{team.id}", done + [name])
            live.put("pick", {"name": name, "team": team.name, "color": team.color})
            msg = f"Picked {name}"
        else:
            msg = "No guests in that team"
    elif action == "unpick":
        live.put("pick", None)
    live.broadcast(**extra)
    return JsonResponse({"msg": msg, "game": game.id if game else None,
                         "card": {"text": card.text, "answer": card.answer} if card else None})


def _clear_stage():
    for key in ["card", "stage", "timer"]:
        live.put(key, None)
    live.put("mode", "board")


@staff_member_required
def panel(request):
    if request.method == "POST":
        p = request.POST
        action = p.get("action")
        if action == "shuffle":
            players, teams = list(Player.objects.all()), list(Team.objects.all())
            random.shuffle(players)
            for i, player in enumerate(players if teams else []):
                player.team = teams[i % len(teams)]
                player.save(update_fields=["team"])
        elif action == "reset_scores":
            Team.objects.update(score=0)
            ScoreEvent.objects.all().delete()
            Vote.objects.all().delete()
            Wish.objects.all().delete()
            for key in ["double", "voting", "timer", "pick", "buzz"] + [f"picked:{t.id}" for t in Team.objects.all()]:
                live.put(key, None)
            live.put("stage", None)
            live.put("mode", "board")
        elif action == "clear_message":
            live.put("message", "")
        elif action == "clear_guests":
            Player.objects.all().delete()
        elif action == "move":
            Player.objects.filter(id=p.get("player")).update(team=get_object_or_404(Team, id=p.get("team")))
        elif action == "remove":
            Player.objects.filter(id=p.get("player")).delete()
        elif action == "add_team":
            name = p.get("name", "").strip()[:30]
            if name and not Team.objects.filter(name=name).exists():
                Team.objects.create(name=name, color=p.get("color", "#38bdf8")[:7])
        elif action == "team":
            name = p.get("name", "").strip()[:30]
            if name and not Team.objects.filter(name=name).exclude(id=p.get("team")).exists():
                Team.objects.filter(id=p.get("team")).update(name=name, color=p.get("color", "#38bdf8")[:7])
        elif action == "delete_team":
            team = get_object_or_404(Team, id=p.get("team"))
            others = list(Team.objects.exclude(id=team.id))
            guests = list(team.players.all())
            if others or not guests:
                for i, player in enumerate(guests):
                    player.team = others[i % len(others)]
                    player.save(update_fields=["team"])
                team.delete()
                live.put("buzz", None)
                live.put("pick", None)
        elif action == "add_game":
            name = p.get("name", "").strip()[:50]
            if name:
                Game.objects.get_or_create(name=name, defaults={
                    "duration": int(p.get("duration") or 30), "secret": "secret" in p,
                    "order": Game.objects.count() + 1})
        elif action == "edit_game":
            name = p.get("name", "").strip()[:50]
            if name and not Game.objects.filter(name=name).exclude(id=p.get("game")).exists():
                Game.objects.filter(id=p.get("game")).update(
                    name=name, duration=int(p.get("duration") or 30), secret="secret" in p)
        elif action == "delete_game":
            if Card.objects.filter(game_id=p.get("game"), id=live.get("card")).exists():
                _clear_stage()
            Game.objects.filter(id=p.get("game")).delete()
        elif action == "add_cards":
            game = get_object_or_404(Game, id=p.get("game"))
            for line in p.get("cards", "").splitlines():
                text, _, answer = line.partition("|")
                if text.strip():
                    Card.objects.create(game=game, text=text.strip()[:240], answer=answer.strip()[:240])
        elif action == "edit_card":
            text = p.get("text", "").strip()[:240]
            if text:
                Card.objects.filter(id=p.get("card")).update(text=text, answer=p.get("answer", "").strip()[:240])
        elif action == "delete_card":
            if str(live.get("card")) == p.get("card"):
                _clear_stage()
            Card.objects.filter(id=p.get("card")).delete()
        elif action == "reset_deck":
            cards = Card.objects.filter(game_id=p.get("game"))
            cards.update(used=False)
            if cards.filter(id=live.get("card")).exists():
                _clear_stage()
        live.broadcast()
        return redirect("panel")

    return render(request, "entry/panel.html", {
        "teams": Team.objects.prefetch_related("players").order_by("name"),
        "players": Player.objects.select_related("team").order_by("name"),
        "games": Game.objects.prefetch_related("cards").annotate(
            total=Count("cards"), left=Count("cards", filter=Q(cards__used=False))).order_by("order", "name"),
    })


def logout_view(request):
    logout(request)
    return redirect("join")