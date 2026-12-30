import csv
import io
import qrcode
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth import logout
from django.db import OperationalError, ProgrammingError
from django.db.models import Count, F, Q
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone

from . import live
from .models import Card, Game, Karaoke, Player, Team

DEFAULT_GAMES = [
    {"name": "Sponge and basin", "duration": 60, "secret": False, "order": 1},
    {"name": "Trivia", "duration": 30, "secret": False, "order": 2},
    {"name": "Charades", "duration": 60, "secret": True, "order": 3},
    {"name": "Pictionary", "duration": 60, "secret": True, "order": 4},
    {"name": "Emoji riddles", "duration": 30, "secret": False, "order": 5},
    {"name": "Five in ten", "duration": 10, "secret": False, "order": 6},
    {"name": "Bible trivia", "duration": 30, "secret": False, "order": 7},
]

TEAM_COLORS = ["#38bdf8", "#f43f5e", "#22c55e", "#f59e0b", "#a855f7", "#ec4899"]


def _is_ajax(request):
    return request.headers.get("x-mode") == "ajax" or request.headers.get("x-requested-with") == "XMLHttpRequest"


def ensure_default_games():
    try:
        if Game.objects.exists():
            return
        for item in DEFAULT_GAMES:
            Game.objects.get_or_create(
                name=item["name"],
                defaults={
                    "duration": item["duration"],
                    "secret": item["secret"],
                    "order": item["order"],
                },
            )
    except (OperationalError, ProgrammingError):
        return


def _serialize_games():
    qs = Game.objects.annotate(
        left=Count("cards", filter=Q(cards__used=False))
    ).order_by("order", "name")
    return [
        {
            "id": g.id,
            "name": g.name,
            "duration": g.duration,
            "secret": g.secret,
            "order": g.order,
            "left": g.left,
        }
        for g in qs
    ]


def _serialize_card(card):
    if not card:
        return None
    return {
        "id": card.id,
        "text": card.text,
        "answer": card.answer,
        "used": card.used,
        "game_id": card.game_id,
    }


def _balanced_team():
    teams = list(Team.objects.annotate(n=Count("players")).order_by("n", "id"))
    if teams:
        return teams[0]
    return Team.objects.create(name="Team 1", color=TEAM_COLORS[0])


def _join_url(request):
    base = request.build_absolute_uri(reverse("join"))
    if base.startswith("http://") and request.META.get("HTTP_X_FORWARDED_PROTO") == "https":
        base = "https://" + base[len("http://") :]
    return base


def qr_png(request):
    img = qrcode.make(_join_url(request))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return HttpResponse(buf.getvalue(), content_type="image/png")


def join(request):
    player = Player.objects.select_related("team").filter(id=request.session.get("player_id")).first()
    if request.method == "POST":
        name = (request.POST.get("name") or "").strip()[:80]
        if name:
            team = _balanced_team()
            player, _ = Player.objects.get_or_create(
                name__iexact=name,
                defaults={"name": name, "team": team},
            )
            if player.team_id is None:
                player.team = team
                player.save(update_fields=["team"])
            request.session["player_id"] = player.id
            live.broadcast()
            return redirect("join")
    return render(request, "entry/join.html", {"player": player, "join_url": _join_url(request)})


def qr_screen(request):
    teams = Team.objects.prefetch_related("players").order_by("name")
    return render(
        request,
        "entry/qr_screen.html",
        {"teams": teams, "join_url": _join_url(request)},
    )


def tv(request):
    ensure_default_games()
    teams = Team.objects.prefetch_related("players").order_by("-score", "name")
    karaoke = Karaoke.objects.select_related("team").order_by("-id").first()
    state = live.game_data()
    return render(
        request,
        "entry/tv.html",
        {
            "teams": teams,
            "karaoke": karaoke,
            "state": state,
            "join_url": _join_url(request),
        },
    )


def dj_guest(request):
    player = Player.objects.select_related("team").filter(id=request.session.get("player_id")).first()
    dj = live.get_dj_state()
    has_pass = bool(
        player
        and dj.get("holder_type") == "player"
        and dj.get("holder_id") == player.id
    )

    if request.method == "POST":
        if not has_pass:
            if _is_ajax(request):
                return JsonResponse({"ok": False, "error": "You do not hold the DJ pass."}, status=403)
            return redirect("dj_guest")

        cmd = request.POST.get("cmd")
        if cmd == "set_track":
            title = (request.POST.get("title") or "").strip()[:120]
            url = (request.POST.get("url") or "").strip()[:500]
            patch = {"playing": True}
            if title:
                patch["title"] = title
            if url:
                patch["url"] = url
            dj = live.set_dj_state(patch)
        elif cmd == "toggle":
            dj = live.set_dj_state({"playing": not bool(dj.get("playing"))})
        elif cmd == "stop":
            dj = live.set_dj_state({"playing": False})

        if _is_ajax(request):
            return JsonResponse({"ok": True, "dj": dj, "state": live.game_data()})
        return redirect("dj_guest")

    return render(
        request,
        "entry/dj.html",
        {"player": player, "dj": dj, "has_pass": has_pass},
    )


@staff_member_required
def hub(request):
    ensure_default_games()
    counts = {
        "teams": Team.objects.count(),
        "players": Player.objects.count(),
        "games": Game.objects.count(),
        "cards": Card.objects.count(),
        "karaoke": Karaoke.objects.count(),
    }
    return render(request, "entry/hub.html", {"counts": counts, "join_url": _join_url(request)})


@staff_member_required
def console(request):
    ensure_default_games()
    games = list(Game.objects.order_by("order", "name"))
    active_id = request.session.get("console_game_id")
    active_game = next((g for g in games if g.id == active_id), games[0] if games else None)

    card_id = request.session.get("console_card_id")
    card = Card.objects.filter(id=card_id, game=active_game).first() if active_game else None
    if active_game and not card:
        card = Card.objects.filter(game=active_game, used=False).order_by("?").first()
        if card:
            request.session["console_card_id"] = card.id

    message = ""

    if request.method == "POST":
        action = (request.POST.get("action") or "").strip()

        if "game_id" in request.POST and not action:
            target_game = get_object_or_404(Game, id=request.POST["game_id"])
            active_game = target_game
            request.session["console_game_id"] = active_game.id
            card = Card.objects.filter(game=active_game, used=False).order_by("?").first()
            request.session["console_card_id"] = card.id if card else None
            message = f"Switched to {active_game.name}"

        elif action == "tv_mode":
            mode = (request.POST.get("mode") or "board").strip()
            applied = live.set_tv_mode(mode)
            message = f"TV → {applied}"

        elif action == "next":
            if active_game:
                card = Card.objects.filter(game=active_game, used=False).order_by("?").first()
                if card:
                    card.used = True
                    card.save(update_fields=["used"])
                    request.session["console_card_id"] = card.id
                    live.set_stage(
                        {
                            "game": active_game.name,
                            "text": card.text,
                            "answer": "",
                            "secret": active_game.secret,
                        }
                    )
                    message = "Next card sent to TV"
                else:
                    request.session.pop("console_card_id", None)
                    message = "Deck empty"

        elif action == "answer":
            if card and active_game:
                live.set_stage(
                    {
                        "game": active_game.name,
                        "text": card.text,
                        "answer": card.answer or "Revealed",
                        "secret": False,
                    }
                )
                message = "Answer revealed on TV"

        elif action == "timer":
            sec = request.POST.get("seconds") or (active_game.duration if active_game else 30)
            live.set_timer(sec)
            message = f"Timer: {sec}s"

        elif action == "clear_stage":
            live.clear_stage()
            message = "Stage cleared"

        elif action == "reuse":
            if active_game:
                Card.objects.filter(game=active_game).update(used=False)
                card = Card.objects.filter(game=active_game).order_by("?").first()
                request.session["console_card_id"] = card.id if card else None
                message = "Deck reset"

        elif action == "score":
            team_id = request.POST.get("team")
            points = int(request.POST.get("points") or 0)
            sound = request.POST.get("sound") or None
            if team_id and points:
                Team.objects.filter(id=team_id).update(score=F("score") + points)
            live.broadcast(sound=sound)
            message = "Score synced"

        elif action == "dj_pass":
            player = Player.objects.select_related("team").filter(id=request.POST.get("player_id")).first()
            if player:
                live.set_dj_state(
                    {
                        "holder_type": "player",
                        "holder_id": player.id,
                        "holder_name": player.name,
                        "team_name": player.team.name if player.team else "Guest",
                        "team_color": player.team.color if player.team else "#38bdf8",
                    }
                )
                message = f"DJ pass → {player.name}"

        elif action == "dj_revoke":
            live.set_dj_state(
                {
                    "holder_type": "admin",
                    "holder_id": None,
                    "holder_name": "Host / Admin",
                    "team_name": "Control Room",
                    "team_color": "#38bdf8",
                    "playing": False,
                }
            )
            message = "DJ pass revoked"

        elif action == "dj_play":
            patch = {"playing": True}
            title = (request.POST.get("title") or "").strip()[:120]
            url = (request.POST.get("url") or "").strip()[:500]
            if title:
                patch["title"] = title
            if url:
                patch["url"] = url
            live.set_dj_state(patch)
            message = "Music playing on TV"

        elif action == "dj_pause":
            live.set_dj_state({"playing": False})
            message = "Music paused"

        if _is_ajax(request):
            left = Card.objects.filter(game=active_game, used=False).count() if active_game else 0
            return JsonResponse(
                {
                    "ok": True,
                    "message": message,
                    "active_game_id": active_game.id if active_game else None,
                    "card": _serialize_card(card),
                    "left": left,
                    "state": live.game_data(),
                }
            )
        return redirect("judge")

    games_meta = _serialize_games()
    players = Player.objects.select_related("team").order_by("name")
    return render(
        request,
        "entry/console.html",
        {
            "games": games_meta,
            "active_game": active_game,
            "card": card,
            "players": players,
            "state": live.game_data(),
        },
    )


@staff_member_required
def karaoke_view(request):
    teams = Team.objects.order_by("name")
    current = Karaoke.objects.select_related("team").order_by("-id").first()
    if request.method == "POST":
        action = request.POST.get("action")
        if action == "start":
            team = get_object_or_404(Team, id=request.POST.get("team"))
            song = (request.POST.get("song") or "").strip()[:140]
            duration = max(15, min(600, int(request.POST.get("duration") or 120)))
            ends = timezone.now() + timezone.timedelta(seconds=duration)
            current = Karaoke.objects.create(team=team, song=song, ends=ends, scores={})
            live.set_tv_mode("karaoke")
        elif action == "score" and current:
            judge = (request.POST.get("judge") or "Host").strip()[:40]
            val = max(1, min(10, int(request.POST.get("score") or 5)))
            scores = dict(current.scores or {})
            scores[judge] = val
            current.scores = scores
            current.save(update_fields=["scores"])
            live.broadcast()
        elif action == "finish" and current:
            current.done = True
            current.save(update_fields=["done"])
            if request.POST.get("award") == "1":
                pts = int(round(current.average * 2))
                Team.objects.filter(id=current.team_id).update(score=F("score") + pts)
            live.broadcast(sound="correct")
        if _is_ajax(request):
            return JsonResponse({"ok": True, "state": live.game_data()})
        return redirect("karaoke")

    history = Karaoke.objects.select_related("team").order_by("-id")[:10]
    return render(
        request,
        "entry/karaoke.html",
        {"teams": teams, "current": current, "history": history},
    )


@staff_member_required
def panel(request):
    ensure_default_games()
    if request.method == "POST":
        action = request.POST.get("action")
        if action == "add_team":
            name = (request.POST.get("name") or "").strip()[:60]
            color = (request.POST.get("color") or "#38bdf8").strip()[:7]
            if name:
                Team.objects.create(name=name, color=color)
        elif action == "delete_team":
            Team.objects.filter(id=request.POST.get("id")).delete()
        elif action == "add_player":
            name = (request.POST.get("name") or "").strip()[:80]
            team = Team.objects.filter(id=request.POST.get("team")).first()
            if name:
                Player.objects.create(name=name, team=team)
        elif action == "delete_player":
            Player.objects.filter(id=request.POST.get("id")).delete()
        elif action == "balance":
            players = list(Player.objects.order_by("id"))
            teams = list(Team.objects.order_by("id"))
            if teams:
                for idx, p in enumerate(players):
                    p.team = teams[idx % len(teams)]
                    p.save(update_fields=["team"])
        elif action == "add_game":
            name = (request.POST.get("name") or "").strip()[:50]
            if name:
                Game.objects.get_or_create(
                    name=name,
                    defaults={
                        "duration": max(5, int(request.POST.get("duration") or 30)),
                        "secret": request.POST.get("secret") == "on",
                        "order": Game.objects.count() + 1,
                    },
                )
        elif action == "add_card":
            game = Game.objects.filter(id=request.POST.get("game")).first()
            text = (request.POST.get("text") or "").strip()[:240]
            answer = (request.POST.get("answer") or "").strip()[:240]
            if game and text:
                Card.objects.create(game=game, text=text, answer=answer)
        elif action == "import_csv":
            game = Game.objects.filter(id=request.POST.get("game")).first()
            upload = request.FILES.get("file")
            if game and upload:
                rows = csv.reader(io.StringIO(upload.read().decode("utf-8", errors="ignore")))
                for row in rows:
                    if not row:
                        continue
                    text = row[0].strip()[:240]
                    answer = row[1].strip()[:240] if len(row) > 1 else ""
                    if text and text.lower() != "text":
                        Card.objects.create(game=game, text=text, answer=answer)
        elif action == "reset_scores":
            Team.objects.update(score=0)
            live.clear_stage()
            live.set_tv_mode("board")
        live.broadcast()
        return redirect("panel")

    return render(
        request,
        "entry/panel.html",
        {
            "teams": Team.objects.prefetch_related("players").order_by("name"),
            "players": Player.objects.select_related("team").order_by("name"),
            "games": _serialize_games(),
            "cards": Card.objects.select_related("game").order_by("-id")[:50],
        },
    )


def logout_view(request):
    logout(request)
    return redirect("join")