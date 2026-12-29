import random
from django.db import transaction
from django.db.models import Count
from django.shortcuts import render, redirect
from .models import Team, Player, Karaoke
import base64, io, socket
import qrcode
from qrcode.image.styledpil import StyledPilImage
from qrcode.image.styles.moduledrawers import RoundedModuleDrawer
from qrcode.image.styles.colormasks import RadialGradiantColorMask

def join(request):
    player = Player.objects.filter(id=request.session.get("player_id")).first()

    if request.method == "POST":
        name = request.POST.get("name", "").strip()[:50]
        if name and not player:
            with transaction.atomic():
                teams = list(Team.objects.annotate(total=Count("players")))
                if teams:
                    smallest = min(t.total for t in teams)
                    team = random.choice([t for t in teams if t.total == smallest])
                    player = Player.objects.create(name=name, team=team)
                    request.session["player_id"] = player.id
        return redirect("join")

    return render(request, "entry/join.html", {"player": player})

def another(request):
    if request.method == "POST":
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
    url = request.build_absolute_uri("/")
    url = url.replace("127.0.0.1", lan_ip()).replace("localhost", lan_ip())

    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_H, box_size=12, border=4)
    qr.add_data(url)
    img = qr.make_image(
        image_factory=StyledPilImage,
        module_drawer=RoundedModuleDrawer(),
        color_mask=RadialGradiantColorMask(center_color=(190, 20, 90), edge_color=(40, 20, 120)),
    )
    buf = io.BytesIO()
    img.save(buf, format="PNG")

    return render(request, "entry/qr.html", {
        "qr": base64.b64encode(buf.getvalue()).decode(),
        "url": url,
        "teams": Team.objects.annotate(total=Count("players")),
    })

from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import F
from .live import broadcast

def tv(request):
    return render(request, "entry/tv.html")

@staff_member_required
def judge(request):
    if request.method == "POST":
        team = request.POST.get("team")
        if team:
            Team.objects.filter(id=team).update(score=F("score") + int(request.POST["points"]))
        broadcast(request.POST.get("sound"))
        return redirect("judge")
    return render(request, "entry/judge.html", {"teams": Team.objects.order_by("name")})

from datetime import timedelta
from django.utils import timezone

SONG_SECONDS = 120

@staff_member_required
def karaoke(request):
    if not request.session.session_key:
        request.session.save()
    judge_id = request.session.session_key

    if request.method == "POST":
        sound = None
        with transaction.atomic():
            current = Karaoke.objects.filter(done=False).last()
            if "start" in request.POST and not current:
                Karaoke.objects.create(team_id=request.POST["start"],
                    ends=timezone.now() + timedelta(seconds=SONG_SECONDS))
            elif "stop" in request.POST and current:
                current.ends = timezone.now()
                current.save()
            elif "score" in request.POST and current and current.left == 0:
                current.scores[judge_id] = max(1, min(10, int(request.POST["score"])))
                current.save()
            elif "finish" in request.POST and current and current.scores:
                Team.objects.filter(id=current.team_id).update(
                    score=F("score") + int(current.average + 0.5))
                current.done = True
                current.save()
                sound = "correct"
        broadcast(sound)
        return redirect("karaoke")

    current = Karaoke.objects.filter(done=False).last()
    return render(request, "entry/karaoke.html", {
        "current": current,
        "mine": current.scores.get(judge_id) if current else None,
        "teams": Team.objects.exclude(karaoke__done=True).order_by("name"),
        "results": Karaoke.objects.filter(done=True).select_related("team"),
        "numbers": range(1, 11),
    })

@staff_member_required
def panel(request):
    if request.method == "POST":
        action = request.POST.get("action", "")
        with transaction.atomic():
            if action == "reset_scores":
                Team.objects.update(score=0)
                Karaoke.objects.all().delete()
            elif action == "clear_guests":
                Player.objects.all().delete()
            elif action == "shuffle":
                teams = list(Team.objects.all())
                players = list(Player.objects.all())
                random.shuffle(players)
                if teams:
                    for i, p in enumerate(players):
                        p.team = teams[i % len(teams)]
                        p.save()
            elif action == "remove":
                Player.objects.filter(id=request.POST["player"]).delete()
            elif action == "rename":
                name = request.POST.get("name", "").strip()[:30]
                if name and not Team.objects.filter(name=name).exists():
                    Team.objects.filter(id=request.POST["team"]).update(name=name)
        broadcast()
        return redirect("panel")

    return render(request, "entry/panel.html", {
        "teams": Team.objects.prefetch_related("players"),
    })

from .models import Card
from .live import send

GAMES = {"Sponge and basin": 60, "Trivia": 30, "Charades": 60, "Pictionary": 60,
         "Emoji riddles": 30, "Five in ten": 10, "Bible trivia": 30}
SECRET = ["Charades", "Pictionary"]

@staff_member_required
def host(request):
    game = request.session.get("game", "Trivia")
    card = Card.objects.filter(id=request.session.get("card"), game=game).first()

    if request.method == "POST":
        if request.POST.get("game") in GAMES:
            game = request.session["game"] = request.POST["game"]
            request.session.pop("card", None)
            send({"stage": {"game": game, "text": "", "answer": ""}})
        action = request.POST.get("action")
        if action == "next":
            card = Card.objects.filter(game=game, used=False).order_by("?").first()
            if card:
                card.used = True
                card.save()
                request.session["card"] = card.id
                text = "Watch your player!" if game in SECRET else card.text
                send({"stage": {"game": game, "text": text, "answer": ""}})
        elif action == "answer" and card:
            send({"stage": {"game": game, "text": card.text, "answer": card.answer}})
        elif action == "timer":
            send({"timer": GAMES[game]})
        elif action == "reuse":
            Card.objects.filter(game=game).update(used=False)
        return redirect("host")

    return render(request, "entry/host.html", {
        "games": GAMES, "game": game, "card": card,
        "left": Card.objects.filter(game=game, used=False).count(),
    })