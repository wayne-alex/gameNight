from django.db import transaction
from entry.models import Card, Game

WORDS = """
Eliud Kipchoge, Faith Kipyegon, David Rudisha, Ferdinand Omanyala, Julius Yego,
Victor Wanyama, McDonald Mariga, Michael Olunga, Catherine Ndereba, Kip Keino,
Jomo Kenyatta, Daniel arap Moi, Mwai Kibaki, Uhuru Kenyatta, William Ruto,
Raila Odinga, Martha Karua, Wangari Maathai, Tom Mboya, Dedan Kimathi,
Lupita Nyong'o, Sauti Sol, Nameless, Nyashinski, Khaligraph Jones,
Otile Brown, Akothee, Eric Omondi, Churchill, Njugush,
Nelson Mandela, Julius Nyerere, Kwame Nkrumah, Haile Selassie, Kofi Annan,
Barack Obama, Donald Trump, Queen Elizabeth II, Mahatma Gandhi, Martin Luther King,
Lionel Messi, Cristiano Ronaldo, Kylian Mbappe, Mohamed Salah, Sadio Mane,
Usain Bolt, Serena Williams, Michael Jordan, LeBron James, Mike Tyson,
Michael Jackson, Bob Marley, Beyonce, Rihanna, Diamond Platnumz,
Burna Boy, Davido, Shakira, Adele, Celine Dion,
Will Smith, Jackie Chan, Dwayne Johnson, Kevin Hart, Charlie Chaplin,
Albert Einstein, Isaac Newton, Bill Gates, Elon Musk, Mark Zuckerberg,
Moses, Noah, King David, King Solomon, Samson,
Goliath, Mary, John the Baptist, Judas, Zacchaeus,
Superman, Batman, Spider-Man, Black Panther, Wonder Woman,
Mickey Mouse, Tom and Jerry, SpongeBob, Shrek, Simba the Lion King,
Cinderella, Pinocchio, Sherlock Holmes, Harry Potter, James Bond,
Santa Claus, Robin Hood, Dracula, Tarzan, Mr Bean,
Matatu conductor, Boda boda rider, Mama mboga, Village chief, Traffic police officer,
Watchman, Pastor, Landlord, Wedding MC, Football commentator,
IEBC returning officer, Weather presenter, News anchor, Tour guide, Flight attendant
"""


def run():
    game = Game.objects.filter(name__iexact="Who Am I").first()
    if not game:
        game = Game.objects.create(name="Who Am I", duration=60, secret=True, order=Game.objects.count() + 1)
    have = {t.lower() for t in Card.objects.filter(game=game).values_list("text", flat=True)}
    words = [w.strip() for w in WORDS.replace("\n", ",").split(",") if w.strip()]
    new = [Card(game=game, text=w, answer="") for w in words if w.lower() not in have]
    Card.objects.bulk_create(new)
    print(f"Added {len(new)} cards. Who Am I now has {Card.objects.filter(game=game).count()}.")


with transaction.atomic():
    run()