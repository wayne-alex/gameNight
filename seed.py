from entry.models import Card

cards = {
 "Trivia": "Capital of Tanzania?=Dodoma|Year of Kenya's independence?=1963|Largest planet?=Jupiter|Number of counties in Kenya?=47|Largest lake in Africa?=Lake Victoria|Highest mountain in Africa?=Kilimanjaro",
 "Bible trivia": "Who built the ark?=Noah|Who was swallowed by a big fish?=Jonah|Who killed Goliath?=David|First book of the Bible?=Genesis|Where was Jesus born?=Bethlehem|Who led Israel out of Egypt?=Moses",
 "Emoji riddles": "🦁👑=The Lion King|🕷️👨=Spider-Man|🚢🧊💔=Titanic|🐟🔍=Finding Nemo|🌧️🐱🐶=Raining cats and dogs|⏰✈️=Time flies",
 "Five in ten": "Name 5 Kenyan towns|Name 5 fruits|Name 5 wild animals|Name 5 car brands|Name 5 things in a kitchen|Name 5 African countries",
 "Charades": "Riding a boda boda|Cooking ugali|Milking a cow|Matatu conductor|Football referee|Chasing a mosquito",
 "Pictionary": "Giraffe|Bicycle|Wedding|Rain|Aeroplane|Chapati",
 "Sponge and basin": "Fill the empty basin! 1 minute",
}
for game, items in cards.items():
    for item in items.split("|"):
        text, _, answer = item.partition("=")
        Card.objects.get_or_create(game=game, text=text, defaults={"answer": answer})