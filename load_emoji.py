from django.db import transaction
from entry.models import Card, Game

RIDDLES = {
"Movie": """
🦁👑|The Lion King
🚢🧊💔|Titanic
🕷️👨|Spider-Man
🦇👨|Batman
🐼🥋|Kung Fu Panda
❄️👸⛄|Frozen
🔍🐠|Finding Nemo
🧸📖|Toy Story
👻🚫|Ghostbusters
🦖🏞️|Jurassic Park
🏠🎈👴|Up
🐀👨‍🍳|Ratatouille
🧙‍♂️💍🌋|The Lord of the Rings
👓⚡🧙|Harry Potter
🏴‍☠️🌊🚢|Pirates of the Caribbean
🚗🏁😤|Fast and Furious
👽📞🏠|E.T.
🦈🌊😱|Jaws
🤖🚗💥|Transformers
🐒🌍👑|Planet of the Apes
🏠👦😱🎄|Home Alone
👸👠🕛|Cinderella
🧞‍♂️🪔🐒|Aladdin
🐘👂✈️|Dumbo
🐜👨|Ant-Man
""",
"Bible story or person": """
🌊🚢🦒🦓|Noah's Ark
🐳🙏|Jonah
🦁🕳️🙏|Daniel in the lions' den
🪨🎯🧔|David and Goliath
💇‍♂️💪🏛️|Samson
🍎🐍🌳|Adam and Eve
🌊↔️🚶|Crossing the Red Sea
🔥🌿🗣️|The burning bush
🌈👘👦|Joseph's coat
🍞🐟👥|Feeding the five thousand
🚶🌊⛈️|Jesus walks on water
💧➡️🍷|Water turned into wine
🌳👀🧔|Zacchaeus
🐷🌾👦🏠|The prodigal son
🎺🧱💥|The walls of Jericho
👶🧺🌊|Baby Moses
⭐🐫🎁|The wise men
🗼🗣️❓|The Tower of Babel
""",
"Saying": """
🌧️🐱🐶|Raining cats and dogs
🍰1️⃣|A piece of cake
🐘🏠|The elephant in the room
🐦⏰🐛|The early bird catches the worm
⏰💰|Time is money
🥶🦶|Cold feet
💔|Broken heart
🐑⚫|Black sheep
🍎👁️|Apple of my eye
🐛📚|Bookworm
🛋️🥔|Couch potato
🌚🔵|Once in a blue moon
🧊🔨|Break the ice
🫘💦|Spill the beans
""",
"Kenyan life": """
🏍️👨|Boda boda rider
📱💸|M-Pesa
🌽🍲|Githeri
🥩🔥|Nyama choma
🚐🎶🗣️|Matatu
🏃‍♂️🥇🇰🇪|Kenyan marathon champion
🦩🌊|Flamingos at Lake Nakuru
🦁🌅🚙|Safari
🍵🌿⛰️|Tea plantation
🗳️📦|Ballot box
🚂🛤️🌴|SGR to Mombasa
🏰🌊🇵🇹|Fort Jesus
🌳👩🏆|Wangari Maathai
🕺🐓|Chicken dance
🥛🐄🏺|Mursik
⛰️❄️🇰🇪|Mount Kenya
🦏🤍|White rhino
🫓☕|Chai and chapati
""",
"Country or place": """
🗼🥐|France
🍕🏛️|Italy
🗻🍣|Japan
🐨🦘|Australia
🍁🏒|Canada
🔺🐪|Egypt
🗽🍔|United States
🧱🐉|China
⚽💃🌴|Brazil
☘️🍀|Ireland
🌷🚲|Netherlands
🐂💃|Spain
🕌🐅🍛|India
🦒🗻🇹🇿|Tanzania
🦍⛰️🌄|Rwanda
""",
"Compound word": """
🌞🌻|Sunflower
🌧️🎀|Rainbow
🍯🌙|Honeymoon
🔥🪰|Firefly
🧈🪰|Butterfly
⭐🐟|Starfish
🐎👞|Horseshoe
🦶⚽|Football
📚🏪|Bookshop
🥜🧈|Peanut butter
🌊🐎|Seahorse
❄️👨|Snowman
🔑🕳️|Keyhole
🌙💡|Moonlight
🖐️👜|Handbag
🦷🖌️|Toothbrush
🍍🍎|Pineapple
🏠🪰|Housefly
🚪🔔|Doorbell
☕🎂|Cupcake
""",
}


def run():
    game = Game.objects.filter(name__iexact="Emoji Riddles").first()
    if not game:
        game = Game.objects.create(name="Emoji Riddles", duration=30, secret=False, order=Game.objects.count() + 1)
    have = set(Card.objects.filter(game=game).values_list("text", flat=True))
    new = []
    for category, block in RIDDLES.items():
        for line in block.strip().splitlines():
            emojis, answer = line.split("|", 1)
            text = f"{category}: {emojis}"
            if text not in have:
                new.append(Card(game=game, text=text, answer=answer))
    Card.objects.bulk_create(new)
    print(f"Added {len(new)} cards. Emoji Riddles now has {Card.objects.filter(game=game).count()}.")


with transaction.atomic():
    run()