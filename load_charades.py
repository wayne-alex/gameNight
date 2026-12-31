from django.db import transaction
from entry.models import Card, Game

WORDS = """
Riding a boda boda, Matatu conductor calling passengers, Hanging on a matatu door, Running to catch a bus, Hawker selling in traffic,
Cooking ugali, Rolling chapati, Lighting a jiko, Peeling potatoes, Slicing sukuma wiki,
Eating nyama choma, Eating very hot food, Drinking sour mursik, Sucking a sugarcane, Eating a juicy mango,
Milking a cow, Chasing a chicken, Digging with a jembe, Fetching water, Splitting firewood,
Washing clothes by hand, Ironing a shirt, Sweeping the compound, Mopping the floor, Washing a car,
Sending M-Pesa, Forgetting your M-Pesa PIN, Looking for network, Phone battery dying, Taking a group selfie,
Voting at a polling station, Politician giving a speech, Traffic police stopping a car, Security guard frisking, Queueing at a bank,
Sneaking into the house late, Waking up late for work, Snoring loudly, Having a nightmare, Sleepwalking,
Brushing teeth, Shaving a beard, Applying lipstick, Plaiting hair, Tying a necktie,
Walking in high heels, Wearing tight trousers, Stepping in mud, Slipping on a banana peel, Stubbing your toe,
Being chased by a dog, Killing a mosquito, Seeing a snake, Scared of a cockroach, Bee stinging you,
Changing a baby diaper, Feeding a crying baby, Proposing marriage, Bride walking down the aisle, Cutting a wedding cake,
Preaching in church, Leading a church choir, Praise and worship, Fainting, Sitting an exam,
Cheating in an exam, Teacher punishing a class, Graduating, Job interview, Sleeping in a meeting,
Football goal celebration, Penalty shootout, Goalkeeper diving, Referee giving a red card, Running a marathon,
Steeplechase, Throwing a javelin, Boxing match, Weightlifting, Swimming,
Surfing, Skiing, Archery, Table tennis, Volleyball serve,
Basketball dunk, Golf swing, Cricket batting, Rugby tackle, Riding a horse,
Flying a plane, Driving a lorry, Rowing a boat, Skydiving, Climbing a mountain,
Fishing, Camping in the rain, Taking photos of lions, Riding a camel, Walking a dog,
Robot, Zombie, Superhero, Ninja, Magician,
Chef, Barber, Dentist, Surgeon, Firefighter,
Photographer, DJ, Comedian, Mechanic, Tailor,
Monkey, Elephant, Penguin, Frog, Giraffe,
Crocodile, Kangaroo, Peacock, Cat cleaning itself, Gorilla,
Playing the guitar, Playing drums, Playing the piano, Blowing a vuvuzela, Singing in the shower,
Isikuti dance, Maasai jumping dance, Slow dance, Breakdancing, Modelling on a runway,
Winning the lottery, Receiving bad news, Feeling very cold, Feeling very hot, Stomach ache,
Toothache, Hiccups, Sneezing, Crying while cutting onions, Laughing at a funeral
"""


def run():
    game = Game.objects.filter(name__iexact="Charades").first()
    if not game:
        game = Game.objects.create(name="Charades", duration=60, secret=True, order=Game.objects.count() + 1)
    have = {t.lower() for t in Card.objects.filter(game=game).values_list("text", flat=True)}
    words = [w.strip() for w in WORDS.replace("\n", ",").split(",") if w.strip()]
    new = [Card(game=game, text=w, answer="") for w in words if w.lower() not in have]
    Card.objects.bulk_create(new)
    print(f"Added {len(new)} cards. Charades now has {Card.objects.filter(game=game).count()}.")


with transaction.atomic():
    run()