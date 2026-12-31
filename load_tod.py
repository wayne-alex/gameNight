from django.db import transaction
from entry.models import Card, Game

TRUTHS = """
Who in your team is always late?
Who in your team is most likely to sleep before midnight?
Who in your team takes the longest to reply to messages?
Who in your team is most likely to become a politician?
Who in your team would survive longest in the village?
Who in your team is the best cook? Who is the worst?
Who in your team talks the most?
Who in your team is most likely to get lost in Nairobi?
Who in your team spends the most time on their phone?
Who in your team is most likely to cry during a movie?
Who in your team is most likely to be rich first?
Who in your team laughs the loudest?
Each of you: what was your biggest win this year?
Each of you: what is one thing you will stop doing in 2027?
Each of you: what are you most thankful for this year?
Each of you: what is the funniest thing that happened to you this year?
Each of you: what food can you never say no to?
Each of you: what was your childhood nickname?
Each of you: what did you want to be when you were young?
Each of you: which song do you secretly love?
One member: what is the most embarrassing thing you did in school?
One member: what is the biggest lie you told as a child?
One member: when did you last pretend your phone was off?
One member: what is the strangest thing you have ever eaten?
One member: have you ever sent a message to the wrong person? What did it say?
One member: what is your most useless talent?
One member: what is one thing on your 2027 list?
One member: which chore do you avoid the most?
One member: what were you once very afraid of?
One member: say something kind about each person in your team
Each of you: tell us the best gift you have ever received
Each of you: tell us your dream holiday
Each of you: tell us the first job you want your children to avoid
Each of you: tell us your favourite school memory
Each of you: tell us the worst haircut you ever had
Each of you: tell us the chore you hated most growing up
Each of you: tell us your favourite childhood game
Each of you: tell us the food you cannot cook well
Each of you: tell us your favourite Kenyan song
Each of you: tell us the movie you can watch again and again
Each of you: tell us one skill you want to learn in 2027
Each of you: tell us the person who inspired you most this year
Each of you: tell us your most annoying habit
Each of you: tell us your best advice for surviving January
Each of you: tell us the app you use the most
Each of you: tell us a place in Kenya you still want to visit
Each of you: tell us your proudest moment
Each of you: tell us the funniest name you were ever called
Each of you: tell us what you would do first with one million shillings
Each of you: tell us the last thing that made you laugh hard
One member: what is the most childish thing you still do?
One member: when did you last cry from laughing?
One member: have you ever pretended to understand something? What was it?
One member: have you ever forgotten someone's name while talking to them?
One member: what is the worst meal you have ever cooked?
One member: have you ever fallen in public? Tell the story?
One member: what is the silliest thing you have spent money on?
One member: have you ever slept in a meeting or a service?
One member: what is your worst matatu experience?
One member: what excuse do you use when you are late?
One member: have you ever given a gift someone else gave you?
One member: what is the longest you have gone without bathing when it was very cold?
One member: have you ever replied 'on the way' while still at home?
One member: what rule did you always break as a child?
One member: what animal scares you the most and why?
One member: what is the worst punishment you got in school?
One member: have you ever sung the wrong words proudly? Which song?
One member: what would you change about your first phone?
One member: which household item do you always lose?
One member: what is one thing people wrongly think about you?
Who in your team is most likely to forget a birthday?
Who in your team is most likely to become a pastor?
Who in your team is most likely to appear on TV?
Who in your team is most likely to start a business?
Who in your team is most likely to finish everyone's food?
Who in your team is most likely to get lost even with a map?
Who in your team is most likely to lose their phone?
Who in your team is most likely to run a marathon?
Who in your team is most likely to adopt ten pets?
Who in your team is most likely to talk their way out of a traffic stop?
Who in your team is most likely to move abroad?
Who in your team is most likely to still be dancing at 5 am?
Who in your team is most likely to keep a secret?
Who in your team is most likely to fail at keeping a secret?
Who in your team is most likely to become a teacher?
Who in your team is most likely to sleep through an alarm?
Who in your team is most likely to win an argument?
Who in your team is most likely to cook for the whole village?
Who in your team is most likely to reply 'K'?
Who in your team is most likely to plan next year's game night?
Each of you: what made you smile this week?
Each of you: what is your favourite meal at home?
Each of you: who would you call first with good news, and why?
Each of you: what is one habit you want to start in 2027?
Each of you: what is your favourite day of the week, and why?
One member: what is the last thing you searched on your phone that you can share?
One member: what is the funniest autocorrect mistake you have made?
One member: have you ever walked into the wrong room or event?
One member: what nickname would you give yourself?
Who in your team is most likely to become famous?
Who in your team is most likely to lose a bet?
Who in your team gives the best advice?
Who in your team takes the most photos?
"""

DARES = """
Sing the chorus of a song as a team
Perform a 30 second choir with a serious conductor
Do a team dance with the same moves
Do the isikuti dance for 20 seconds
Do the Maasai jumping dance for 20 seconds
Walk like models on a runway, one after another
Act out a matatu at the stage with a conductor and passengers
Create a team slogan and shout it
Make a 30 second advert for ugali
Read the news as a TV anchor about tonight
Commentate a football match while your team plays it in slow motion
Give a campaign speech promising free chapati
Pose as a family photo and freeze for 15 seconds
Form the numbers 2027 using your bodies
Make a human statue of a football goal celebration
Imitate five different animals at once
Speak only in Sheng until your next turn
Say a tongue twister three times fast, one member
Do a slow motion race across the room
Sing Happy Birthday like an opera
Perform a wedding entrance dance
Make up a rap about your team
Everyone laughs in a different style for 15 seconds
Balance a book on one member's head and walk across the room
Do ten jumping jacks together while counting in Kiswahili
Preach a one minute message about the importance of sharing food
Teach the other teams one dance move
Act like your phones have no network
Greet the judges like you are meeting your in-laws
Give a New Year toast on behalf of everyone
Act out a traffic jam in Nairobi as a team
Act out a wedding committee meeting as a team
Act out a village baraza as a team
Act out a football penalty shootout as a team
Act out a chicken chase as a team
Act out a crowded market day as a team
Act out a power blackout at night as a team
Act out an airport arrival of a superstar as a team
Act out a school assembly as a team
Act out an exam room with a strict teacher as a team
Act out a safari watching lions as a team
Act out a barber shop on a busy day as a team
Act out a marathon finish as a team
Act out a marriage proposal gone wrong as a team
Act out a matatu breakdown as a team
Act out a church harambee as a team
Act out a birthday surprise as a team
Act out a rainy day with no umbrella as a team
Act out a gym on the first week of January as a team
Act out a phone shop with an angry customer as a team
Sing a gospel song together
Sing a lullaby together
Sing the national anthem of an imaginary country your team invents together
Sing a song about chapati together
Sing a song about Monday morning together
Sing a song with animal sounds instead of words together
Sing a song in slow motion together
Sing a song as if you have a bad flu together
Walk like penguins across the room
Walk like crabs to the other side and back
Make a human train and go round the room once
Do a robot dance for 20 seconds
Do a dance using only your shoulders
Do a slow dance with an imaginary partner
Play an invisible band with every member on an instrument
Do a victory lap like Olympic champions
Freeze as statues until the judge counts to ten
Pass an invisible hot potato around the team
Row an imaginary boat while singing
Do a mirror dance in pairs
Stand on one leg together for 20 seconds
Say the alphabet backwards as a team
Count down from 30 in Kiswahili, one member at a time
Name ten counties in 20 seconds
Name ten animals starting with different letters
Make the loudest team cheer
Whisper a sentence down the team and say the final version
Give every member a new nickname
Draw a team logo in the air and explain it
Compose a four line poem about 2027
Introduce your team like a wrestling announcer
Sell an ordinary spoon as a luxury item
Report live from the party as a journalist
Do a fashion show using only items near you
Act as tour guides for this room
Hold a press conference about losing the game
Thank the host with an award speech
Teach a greeting in any mother tongue
Act out a family sharing one TV remote
Act out a politician visiting a village
Act out fans watching their team lose
Act out a nurse giving injections to scared patients
Act out a long queue at the bank
Do a team handshake with at least five moves
Hum a popular tune until another team guesses it
Tell a short story, each member adding one word at a time
Sing the alphabet to a gospel tune
Dance as if the floor is very hot
Walk in slow motion like action movie heroes
Everyone pose like a different animal and freeze
Make a weather report about the mood in this room
"""


def run():
    game = Game.objects.filter(name__iexact="Truth or Dare").first()
    if not game:
        game = Game.objects.create(name="Truth or Dare", duration=60, secret=False, order=Game.objects.count() + 1)
    have = set(Card.objects.filter(game=game).values_list("text", flat=True))
    cards = [f"TRUTH: {t}" for t in TRUTHS.strip().splitlines()] + [f"DARE: {d}" for d in DARES.strip().splitlines()]
    new = [Card(game=game, text=c, answer="") for c in cards if c not in have]
    Card.objects.bulk_create(new)
    print(f"Added {len(new)} cards. Truth or Dare now has {Card.objects.filter(game=game).count()}.")


with transaction.atomic():
    run()