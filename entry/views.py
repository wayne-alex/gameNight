import base64
import io
import random
import socket
from datetime import timedelta

from django.contrib.admin.views.decorators import staff_member_required
from django.db import transaction, models
from django.db.models import Count, F
from django.shortcuts import redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST
import qrcode
from qrcode.image.styledpil import StyledPilImage
from qrcode.image.styles.colormasks import SolidFillColorMask
from qrcode.image.styles.moduledrawers import RoundedModuleDrawer

from .live import broadcast, set_stage, set_timer, set_winner_mode
from .models import Card, Game, Karaoke, Player, Team

DEFAULT_GAMES = [
    ("Sponge and basin", 60, False, 1),
    ("Trivia", 30, False, 2),
    ("Charades", 60, True, 3),
    ("Pictionary", 60, True, 4),
    ("Emoji riddles", 30, False, 5),
    ("Five in ten", 10, False, 6),
    ("Bible trivia", 30, False, 7),
]
ALLOWED_POINTS = {-10, -5, -3, -2, 2, 5, 10, 15}
ALLOWED_SOUNDS = {"correct", "wrong", "buzzer"}
SONG_SECONDS = 120


def ensure_default_games():
    if not Game.objects.exists():
        Game.objects.bulk_create([
            Game(name=n, duration=d, secret=s, order=o)
            for n, d, s, o in DEFAULT_GAMES
        ])


def join(request):
    player = Player.objects.select_related("team").filter(id=request.session.get("player_id")).first()
    if request.method == "POST":
        name = request.POST.get("name", "").strip()[:50]
        if name and not player:
            with transaction.atomic():
                teams = list(Team.objects.select_for_update().annotate(total=Count("players")))
                if teams:
                    smallest = min(t.total for t in teams)
                    team = random.choice([t for t in teams if t.total == smallest])
                    player = Player.objects.create(name=name, team=team)
                    request.session["player_id"] = player.id
                    broadcast()
        return redirect("join")

    squad = player.team.players.order_by("name") if player else []
    return render(request, "entry/join.html", {"player": player, "squad": squad})


@require_POST
def another(request):
    request.session.pop("player_id", None)
    return redirect("join")


def lan_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


def qr_screen(request):
    ip = lan_ip()
    url = request.build_absolute_uri("/").replace("127.0.0.1", ip).replace("localhost", ip)
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_H, box_size=12, border=2)
    qr.add_data(url)
    img = qr.make_image(
        image_factory=StyledPilImage,
        module_drawer=RoundedModuleDrawer(),
        color_mask=SolidFillColorMask(back_color=(255, 255, 255), front_color=(11, 15, 28)),
    )
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    teams = Team.objects.annotate(total=Count("players")).order_by("name")
    total_players = sum(t.total for t in teams)
    return render(request, "entry/qr.html", {
        "qr": base64.b64encode(buf.getvalue()).decode(),
        "url": url,
        "teams": teams,
        "total_players": total_players,
    })


def tv(request):
    return render(request, "entry/tv.html")


@staff_member_required
def console(request):
    ensure_default_games()
    games = list(Game.objects.annotate(left=Count("cards", filter=models.Q(cards__used=False))))
    active_game = Game.objects.filter(id=request.session.get("game_id")).first() or (games[0] if games else None)
    card = Card.objects.filter(id=request.session.get("card_id"), game=active_game).first() if active_game else None

    if request.method == "POST":
        # AJAX/fetch scoring & sound endpoint
        if request.headers.get("x-mode") == "score":
            team_id = request.POST.get("team")
            sound = request.POST.get("sound")
            sound = sound if sound in ALLOWED_SOUNDS else None
            try:
                pts = int(request.POST.get("points", 0))
            except (TypeError, ValueError):
                pts = 0
            if team_id and pts in ALLOWED_POINTS:
                Team.objects.filter(id=team_id).update(score=F("score") + pts)
            broadcast(sound)
            from django.http import JsonResponse
            return JsonResponse({"ok": True, "teams": list(Team.objects.order_by("-score", "name").values("id", "name", "color", "score"))})

        if "game_id" in request.POST:
            chosen = Game.objects.filter(id=request.POST["game_id"]).first()
            if chosen:
                active_game = chosen
                request.session["game_id"] = chosen.id
                request.session.pop("card_id", None)
                card = None
                set_stage({"game": chosen.name, "text": "", "answer": "", "secret": chosen.secret})

        action = request.POST.get("action")
        if active_game:
            if action == "next":
                card = Card.objects.filter(game=active_game, used=False).order_by("?").first()
                if card:
                    card.used = True
                    card.save(update_fields=["used"])
                    request.session["card_id"] = card.id
                    tv_text = "Watch your player!" if active_game.secret else card.text
                    set_stage({"game": active_game.name, "text": tv_text, "answer": "", "secret": active_game.secret})
            elif action == "answer" and card:
                set_stage({"game": active_game.name, "text": card.text, "answer": card.answer, "secret": False})
            elif action == "clear_stage":
                set_stage(None)
            elif action == "timer":
                custom = request.POST.get("seconds")
                try:
                    sec = int(custom) if custom else active_game.duration
                except ValueError:
                    sec = active_game.duration
                set_timer(sec)
            elif action == "reuse":
                Card.objects.filter(game=active_game).update(used=False)
            elif action == "toggle_winner":
                from django.core.cache import cache
                from .live import KEY_WINNER
                set_winner_mode(not bool(cache.get(KEY_WINNER, False)))

        return redirect("judge")

    return render(request, "entry/console.html", {
        "games": games,
        "active_game": active_game,
        "card": card,
        "teams": Team.objects.order_by("name"),
    })


@staff_member_required
def karaoke(request):
    if not request.session.session_key:
        request.session.save()
    judge_id = request.session.session_key

    if request.method == "POST":
        sound = None
        with transaction.atomic():
            current = Karaoke.objects.select_for_update().filter(done=False).last()
            if "start" in request.POST and not current:
                Karaoke.objects.create(team_id=request.POST["start"], ends=timezone.now() + timedelta(seconds=SONG_SECONDS))
            elif "stop" in request.POST and current:
                current.ends = timezone.now()
                current.save(update_fields=["ends"])
            elif "score" in request.POST and current and current.left == 0:
                try:
                    scores = dict(current.scores or {})
                    scores[judge_id] = max(1, min(10, int(request.POST["score"])))
                    current.scores = scores
                    current.save(update_fields=["scores"])
                except (TypeError, ValueError):
                    pass
            elif "finish" in request.POST and current and current.scores:
                award = int(current.average + 0.5)
                Team.objects.filter(id=current.team_id).update(score=F("score") + award)
                current.done = True
                current.save(update_fields=["done"])
                sound = "correct"
        broadcast(sound)
        return redirect("karaoke")

    current = Karaoke.objects.filter(done=False).last()
    return render(request, "entry/karaoke.html", {
        "current": current,
        "mine": (current.scores or {}).get(judge_id) if current else None,
        "teams": Team.objects.exclude(karaoke__done=True).order_by("name"),
        "results": Karaoke.objects.filter(done=True).select_related("team"),
        "numbers": range(1, 11),
    })


@staff_member_required
def panel(request):
    ensure_default_games()
    if request.method == "POST":
        action = request.POST.get("action", "")
        with transaction.atomic():
            if action == "reset_scores":
                Team.objects.update(score=0)
                Karaoke.objects.all().delete()
            elif action == "clear_guests":
                Player.objects.all().delete()
            elif action == "shuffle":
                teams = list(Team.objects.order_by("id"))
                players = list(Player.objects.order_by("id"))
                random.shuffle(players)
                if teams:
                    for i, p in enumerate(players):
                        p.team = teams[i % len(teams)]
                    Player.objects.bulk_update(players, ["team"])
            elif action == "move_player":
                Player.objects.filter(id=request.POST.get("player")).update(team_id=request.POST.get("team"))
            elif action == "remove_player":
                Player.objects.filter(id=request.POST.get("player")).delete()
            elif action == "update_team":
                team = Team.objects.filter(id=request.POST.get("team")).first()
                if team:
                    name = request.POST.get("name", "").strip()[:30]
                    color = request.POST.get("color", team.color).strip()[:7]
                    if name and not Team.objects.exclude(id=team.id).filter(name=name).exists():
                        team.name = name
                    if color.startswith("#") and len(color) in (4, 7):
                        team.color = color
                    team.save()
            elif action == "add_game":
                name = request.POST.get("name", "").strip()[:50]
                duration = max(5, min(600, int(request.POST.get("duration", 30) or 30)))
                secret = bool(request.POST.get("secret"))
                if name:
                    Game.objects.get_or_create(name=name, defaults={"duration": duration, "secret": secret, "order": Game.objects.count() + 1})
            elif action == "delete_game":
                Game.objects.filter(id=request.POST.get("game")).delete()
            elif action == "add_cards":
                game = Game.objects.filter(id=request.POST.get("game")).first()
                raw = request.POST.get("cards", "")
                created = []
                if game:
                    for line in raw.splitlines():
                        line = line.strip()
                        if not line:
                            continue
                        if "|" in line:
                            q, a = [x.strip() for x in line.split("|", 1)]
                        else:
                            q, a = line, ""
                        created.append(Card(game=game, text=q[:240], answer=a[:240]))
                    if created:
                        Card.objects.bulk_create(created)
            elif action == "reset_game_cards":
                Card.objects.filter(game_id=request.POST.get("game")).update(used=False)
        broadcast()
        return redirect("panel")

    return render(request, "entry/panel.html", {
        "teams": Team.objects.prefetch_related("players").order_by("name"),
        "games": Game.objects.annotate(
            total_cards=Count("cards"),
            left_cards=Count("cards", filter=models.Q(cards__used=False)),
        ),
    })