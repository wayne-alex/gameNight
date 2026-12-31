from django.db import transaction
from entry.models import Card, Game

WORDS = """
Matatu, Boda boda, Tuk tuk, Handcart, Ugali, Chapati, Mandazi, Nyama choma, Sukuma wiki, Githeri,
Samosa, Smokie pasua, Roasted maize, Jiko, Sufuria, Kiondo, Leso, Maasai shuka, Rungu, Calabash,
Giraffe, Elephant, Rhino, Flamingo, Wildebeest migration, Crocodile, Hippo, Zebra crossing, Ostrich, Camel,
Mount Kenya, Rift Valley, Fort Jesus, KICC, Dhow, Tea plantation, Maize farm, Water tank, M-Pesa shop, Kiosk,
Mama mboga, Shoe shiner, Watchman, Traffic police, Voter queue, Ballot box, Marathon runner, Steeplechase, Safari Rally, Baobab tree,
Umbrella, Bicycle, Ladder, Scissors, Toothbrush, Candle, Kettle, Padlock, Spectacles, Wheelbarrow,
Mosquito net, Fridge, Television, Laptop, Phone charger, Power bank, Headphones, Remote control, Iron box, Blender,
Banana, Pineapple, Watermelon, Avocado, Mango tree, Pizza, Ice cream, Birthday cake, Popcorn, Soda bottle,
Butterfly, Spider web, Snail, Octopus, Penguin, Kangaroo, Shark, Bat, Chameleon, Porcupine,
Doctor, Farmer, Pilot, Chef, Barber, Carpenter, Firefighter, Teacher, Fisherman, Photographer,
Aeroplane, Helicopter, Submarine, Rocket, Train, Tractor, Ambulance, Canoe, Parachute, Hot air balloon,
Rainbow, Volcano, Waterfall, Desert, Island, Lightning, Sunset, Full moon, Flood, Drought,
Wedding, Funeral, Graduation, Church choir, Football match, Traffic jam, Power blackout, Fireworks, Camping, Birthday party,
Dancing, Snoring, Sneezing, Swimming, Cooking, Fishing, Skipping rope, Taking a selfie, Brushing teeth, Washing clothes,
Eiffel Tower, Pyramids, Statue of Liberty, Igloo, Lighthouse, Windmill, Castle, Bridge, Tent, Skyscraper,
Broken heart, Nightmare, Gossip, Jealousy, Hunger, Secret, Time travel, Gravity, Echo, Inflation,
Network problem, Loan app, Low battery, Spoilt brat, Early bird, Couch potato, Cold feet, Piece of cake, Black sheep, Raining cats and dogs
"""


def run():
    game = Game.objects.filter(name__iexact="Pictionary").first()
    if not game:
        game = Game.objects.create(name="Pictionary", duration=60, secret=True, order=Game.objects.count() + 1)
    have = {t.lower() for t in Card.objects.filter(game=game).values_list("text", flat=True)}
    words = [w.strip() for w in WORDS.replace("\n", ",").split(",") if w.strip()]
    new = [Card(game=game, text=w, answer="") for w in words if w.lower() not in have]
    Card.objects.bulk_create(new)
    print(f"Added {len(new)} cards. Pictionary now has {Card.objects.filter(game=game).count()}.")


with transaction.atomic():
    run()