from django.db import transaction
from entry.models import Card, Game

THINGS = """
Kenyan counties, Counties starting with K, Kenyan lakes, Kenyan rivers, Kenyan national parks,
Towns between Nairobi and Eldoret, Towns at the coast, Kenyan presidents and vice presidents, Kenyan runners, Kenyan musicians,
Kenyan comedians, Kenyan TV stations, Kenyan radio stations, Kenyan banks, Kenyan universities,
Kenyan football clubs, Kenyan communities, Kenyan foods, Swahili greetings, Sheng words,
Estates in Nairobi, Estates in Eldoret, Matatu routes or saccos, Things sold in traffic, Things in a mama mboga stall,
African countries, East African countries, African capitals, Countries in Europe, Countries in Asia,
Countries in South America, Countries starting with S, Countries with red on their flag, World capital cities, Islands,
Fruits, Vegetables, Cereals and grains, Drinks without alcohol, Spices,
Foods eaten with ugali, Snacks, Breakfast foods, Things you fry, Sweet things,
Wild animals, Domestic animals, Birds, Fish or sea creatures, Insects,
Animals with stripes or spots, Animals that lay eggs, Animals starting with C, Baby animal names, Things that fly,
Things in a kitchen, Things in a bedroom, Things in a bathroom, Things in a classroom, Things in a church,
Things in a hospital, Things in a hardware shop, Things in a handbag, Things in an office, Things on a farm,
Things that are round, Things that are red, Things that are green, Things that are white, Things that are sharp,
Things that are cold, Things that are hot, Things that use electricity, Things with wheels, Things with keys,
Things you wear on your head, Things you wear on your feet, Things you can sit on, Things you can open, Things you do in the morning,
Books of the Old Testament, Books of the New Testament, Disciples of Jesus, Women in the Bible, Kings in the Bible,
Animals in the Bible, Miracles of Jesus, Gospel songs, Christmas words, Things at a wedding,
Football players, English Premier League clubs, Sports played with a ball, Sports without a ball, Olympic events,
Phone brands, Car brands, Apps on your phone, Social media platforms, Programming languages,
Computer parts, Jobs, Parts of the body, Human organs,
Planets, Chemical elements, Shapes, Colours, Musical instruments,
Cartoon characters, Superheroes, Movies, Dance styles, Board and card games,
Boys' names starting with J, Girls' names starting with M, Surnames starting with O, Words that rhyme with cat, Words starting with Q,
Excuses for being late, Reasons to be happy, New Year resolutions, Things people do at midnight on 31st, Things that annoy you
"""


def run():
    game = Game.objects.filter(name__iexact="Five in 10").first()
    if not game:
        game = Game.objects.create(name="Five in 10", duration=10, secret=False, order=Game.objects.count() + 1)
    have = set(Card.objects.filter(game=game).values_list("text", flat=True))
    items = [w.strip() for w in THINGS.replace("\n", ",").split(",") if w.strip()]
    cards = [f"Name five: {w}" for w in items]
    new = [Card(game=game, text=c, answer="") for c in cards if c not in have]
    Card.objects.bulk_create(new)
    print(f"Added {len(new)} cards. Five in 10 now has {Card.objects.filter(game=game).count()}.")


with transaction.atomic():
    run()