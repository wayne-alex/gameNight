import random

from django.db import transaction
from entry.models import Card, Game

# name, seconds, hide on TV (only used for games that don't exist yet)
GAMES = [
    ("Trivia", 30, False), ("Pictionary", 60, True), ("Truth or Dare", 60, False),
    ("Charades", 60, True), ("Who Am I", 60, True), ("Emoji Riddles", 30, False),
    ("Five in 10", 10, False),
]

TRIVIA = """
In what year did Kenya gain independence?|1963
Kenya became a republic on 12 December of which year?|1964
Who was Kenya's first Vice President?|Jaramogi Oginga Odinga
Who was Kenya's second Vice President?|Joseph Murumbi
Who was Kenya's second President?|Daniel arap Moi
Who was Kenya's third President?|Mwai Kibaki
In what year was the current Constitution of Kenya promulgated?|2010
How many counties does Kenya have?|47
How many parliamentary constituencies does Kenya have?|290
What is the county code of Mombasa?|001
What is the county code of Nairobi?|047
What is the county code of Uasin Gishu?|027
Which is Kenya's largest county by land area?|Marsabit
Which is Kenya's smallest county by land area?|Mombasa
What is the longest river in Kenya?|River Tana
What is the highest peak of Mount Kenya?|Batian
Which is the largest lake found mostly inside Kenya?|Lake Turkana
How many countries share a land border with Kenya?|Five
Which ocean borders Kenya?|Indian Ocean
What is Kenya's international dialling code?|+254
Who was the first African woman to win the Nobel Peace Prize?|Wangari Maathai
In what year did Wangari Maathai win the Nobel Peace Prize?|2004
What movement did Wangari Maathai found?|The Green Belt Movement
Which Portuguese-built fort stands in Mombasa?|Fort Jesus
In which county are the Gedi Ruins?|Kilifi
Which coastal Old Town in Kenya is a UNESCO World Heritage Site and famous for donkeys?|Lamu
Which national park near Naivasha is known for its gorges and cycling?|Hell's Gate
Which national park is famous for elephants with Kilimanjaro in the background?|Amboseli
Which is Kenya's oldest national park?|Nairobi National Park
In which reserve does Kenya's Great Wildebeest Migration take place?|Maasai Mara
Which river do wildebeest famously cross in the Maasai Mara?|Mara River
In which town are Thomson's Falls?|Nyahururu
Which mountain on the Kenya-Uganda border has Kitum Cave?|Mount Elgon
Menengai Crater is next to which city?|Nakuru
Which Rift Valley lake near Nakuru is famous for flamingos?|Lake Nakuru
Which county is best known for tea estates and frequent afternoon rain?|Kericho
Which town is famous for its pineapple plantations?|Thika
Which city is nicknamed the City of Champions?|Eldoret
Who led the Mau Mau and was executed in 1957?|Dedan Kimathi
Which woman led the Giriama resistance against the British?|Mekatilili wa Menza
Who was the Nandi leader who resisted the building of the railway?|Koitalel arap Samoei
In which town were the Kapenguria Six tried?|Kapenguria
Which national day is celebrated on 1 June?|Madaraka Day
Which national day is celebrated on 20 October?|Mashujaa Day
What does the Swahili word Harambee mean?|Pulling together
What are the first words of Kenya's national anthem?|Ee Mungu nguvu yetu
What do the white stripes on the Kenyan flag stand for?|Peace
What does the red on the Kenyan flag stand for?|The blood shed for independence
What is on the shield at the centre of Kenya's coat of arms?|A rooster holding an axe
In what year was M-Pesa launched?|2007
Which company runs M-Pesa in Kenya?|Safaricom
In what year did the Nairobi to Mombasa SGR passenger service start?|2017
What does KICC stand for?|Kenyatta International Convention Centre
What is the name of Nairobi's main international airport?|Jomo Kenyatta International Airport
Which airport serves Mombasa?|Moi International Airport
Who wrote the novel Weep Not, Child?|Ngugi wa Thiong'o
Who wrote the novel The River Between?|Ngugi wa Thiong'o
Who wrote The Promised Land and was a pioneer Kenyan woman writer?|Grace Ogot
Which Kenyan actress won an Oscar for 12 Years a Slave?|Lupita Nyong'o
In which country was Lupita Nyong'o born?|Mexico
Which Kenyan group sang Sura Yako?|Sauti Sol
Who was the first person to run a marathon in under two hours, in 2019?|Eliud Kipchoge
In which city did Kipchoge run his sub two hour marathon?|Vienna
Who set the 800m world record at the London 2012 Olympics?|David Rudisha
Which Kenyan woman won Olympic 1500m gold in 2016, 2020 and 2024?|Faith Kipyegon
Which Kenyan won a world javelin title after learning from YouTube?|Julius Yego
Which Kenyan sprinter is known for setting the African 100m record in 2021?|Ferdinand Omanyala
What is the nickname of Kenya's men's national football team?|Harambee Stars
What is the nickname of Kenya's women's national football team?|Harambee Starlets
What is the nickname of Kenya's rugby sevens team?|Shujaa
What is the nickname of Kenya's women's volleyball team?|Malkia Strikers
Which Kenyan footballer played in midfield for Tottenham Hotspur?|Victor Wanyama
What is the highest mountain in Africa?|Mount Kilimanjaro
What is the largest lake in Africa?|Lake Victoria
Which is the largest country in Africa by area?|Algeria
Which is the most populous country in Africa?|Nigeria
What is the capital of Ethiopia?|Addis Ababa
What is the official capital of Tanzania?|Dodoma
What is the capital of Rwanda?|Kigali
What is the capital of Ghana?|Accra
What is the capital of Senegal?|Dakar
What is the capital of Australia?|Canberra
What is the capital of Canada?|Ottawa
What is the capital of Turkey?|Ankara
What is the capital of Brazil?|Brasilia
What is the capital of Switzerland, where the parliament sits?|Bern
Which African country was formerly called Abyssinia?|Ethiopia
Which African country was formerly called Upper Volta?|Burkina Faso
Which African country was formerly called Nyasaland?|Malawi
Which country was formerly called Northern Rhodesia?|Zambia
Which was the first sub-Saharan colony to gain independence, in 1957?|Ghana
In what year did Nelson Mandela become President of South Africa?|1994
On which island was Mandela held for 18 years?|Robben Island
In which city is the African Union headquarters?|Addis Ababa
In which city is the UN Environment Programme headquarters?|Nairobi
Which waterfall lies between Zambia and Zimbabwe?|Victoria Falls
Which canal links the Mediterranean and Red Seas?|Suez Canal
Which desert covers much of North Africa?|Sahara
Which country has the city of Timbuktu?|Mali
Which African country is completely surrounded by South Africa and is mountainous?|Lesotho
Which country hosted the 2010 FIFA World Cup?|South Africa
Which African team reached the 2022 World Cup semi-finals?|Morocco
Which country won the 2022 FIFA World Cup?|Argentina
How many players of one team are on a netball court?|Seven
How many players of one team are on a volleyball court?|Six
How many players are in a rugby union team on the field?|15
How long is a marathon in kilometres?|42.195
How many rings are on the Olympic flag?|Five
In which sport do you use a shuttlecock?|Badminton
Which country does Usain Bolt come from?|Jamaica
Which club plays home games at Old Trafford?|Manchester United
Which club plays home games at Anfield?|Liverpool
How often is the FIFA World Cup held?|Every four years
What is the largest planet in the solar system?|Jupiter
Which planet is closest to the Sun?|Mercury
Which planet is the hottest?|Venus
Which planet is known as the Red Planet?|Mars
Which planet is famous for its bright rings?|Saturn
Who was the first person to walk on the Moon?|Neil Armstrong
What is the chemical symbol for gold?|Au
What is the chemical symbol for iron?|Fe
What is the chemical symbol for sodium?|Na
What is the chemical symbol for potassium?|K
Which gas do plants take in for photosynthesis?|Carbon dioxide
Which gas makes up most of the air?|Nitrogen
What is the hardest natural substance?|Diamond
How many bones are in an adult human body?|206
What is the largest organ of the human body?|The skin
Which organ produces insulin?|Pancreas
How many chambers does the human heart have?|Four
Which blood group is known as the universal donor?|O negative
Which vitamin does the skin make from sunlight?|Vitamin D
Which disease is spread by the female Anopheles mosquito?|Malaria
What is the powerhouse of the cell?|Mitochondrion
At what temperature does water boil at sea level in Celsius?|100
What is the largest mammal in the world?|Blue whale
What is the tallest animal in the world?|Giraffe
What is the fastest land animal?|Cheetah
Which is the largest bird in the world?|Ostrich
Which mammal can truly fly?|Bat
How many legs does a spider have?|Eight
What is a group of lions called?|A pride
What is a baby kangaroo called?|A joey
What does CPU stand for?|Central Processing Unit
What does RAM stand for?|Random Access Memory
What does URL stand for?|Uniform Resource Locator
What does USB stand for?|Universal Serial Bus
What does PDF stand for?|Portable Document Format
Who co-founded Microsoft with Paul Allen?|Bill Gates
Who co-founded Apple with Steve Wozniak and Ronald Wayne?|Steve Jobs
Who founded Facebook?|Mark Zuckerberg
Who is credited with inventing the World Wide Web?|Tim Berners-Lee
How many bits make one byte?|Eight
What is the largest ocean?|Pacific Ocean
Which is the largest continent?|Asia
Which is the smallest country in the world?|Vatican City
Which country is the largest by area?|Russia
Which country is shaped like a boot?|Italy
Which country is called the Land of the Rising Sun?|Japan
In which country are the pyramids of Giza?|Egypt
In which country is the Taj Mahal?|India
In which city is the Eiffel Tower?|Paris
In which country is Machu Picchu?|Peru
What is the currency of Japan?|Yen
What is the currency of South Africa?|Rand
What is the currency of Ethiopia?|Birr
What is the currency of Nigeria?|Naira
What is the currency of Ghana?|Cedi
In what year did the Second World War end?|1945
In what year did the First World War begin?|1914
In what year did the Berlin Wall fall?|1989
Who was the first President of the United States?|George Washington
Who painted the Mona Lisa?|Leonardo da Vinci
Who wrote Romeo and Juliet?|William Shakespeare
Who wrote Things Fall Apart?|Chinua Achebe
Who is known as the King of Pop?|Michael Jackson
Which Jamaican singer recorded No Woman, No Cry with the Wailers?|Bob Marley
How many strings does a standard guitar have?|Six
How many sides does a hexagon have?|Six
How many degrees are in a triangle?|180
What is the only even prime number?|2
What is the square root of 144?|12
What is 15 percent of 200?|30
What is the Roman numeral for 50?|L
How many days are in a leap year?|366
How many minutes are in a full day?|1440
Which colour do you get by mixing blue and yellow paint?|Green
Which is the county headquarters of Uasin Gishu?|Eldoret
Which is the county headquarters of Kakamega?|Kakamega
What is the headquarters town of Turkana County?|Lodwar
What is the headquarters town of Nandi County?|Kapsabet
What is the headquarters town of Elgeyo Marakwet County?|Iten
Which town is world famous as a high altitude training base for runners?|Iten
In which county is Kakamega Forest mainly found?|Kakamega
How many senators are elected directly by counties in Kenya?|47
What is the maximum number of terms a Kenyan President can serve?|Two
What does IEBC stand for?|Independent Electoral and Boundaries Commission
What is the minimum voting age in Kenya?|18
What is the Swahili word for freedom, shouted at independence?|Uhuru
What is the Swahili name for a lion?|Simba
What is the Swahili name for an elephant?|Ndovu (tembo also accepted)
What is the Swahili name for a giraffe?|Twiga
Which animals make up the Big Five?|Lion, leopard, elephant, buffalo, rhino
Which Kenyan conservancy was home to Sudan, the last male northern white rhino?|Ol Pejeta
What is the name of the Kenyan public service vehicle known for loud music and art?|Matatu
Which flour is used to make ugali in most Kenyan homes?|Maize flour
Which Kenyan dish mashes maize, beans, potatoes and greens together?|Mukimo
How many Great Lakes are in North America?|Five
How many teeth does a typical adult human have, including wisdom teeth?|32
In what year did Kenya gain internal self-government?|1963
Which British colony name did Kenya officially take in 1920?|Kenya Colony
What was the area called before it became Kenya Colony in 1920?|East Africa Protectorate
In what year was the State of Emergency declared in colonial Kenya?|1952
Which colonial Governor declared the 1952 State of Emergency?|Sir Evelyn Baring
Which two political parties dominated Kenya at independence?|KANU and KADU
In what year did KADU dissolve and join KANU?|1964
Who was Kenya's first Attorney General?|Charles Njonjo
Which politician and trade unionist was assassinated in Nairobi in 1969?|Tom Mboya
Which Nyandarua MP was assassinated in 1975?|J. M. Kariuki
Which Foreign Affairs Minister was murdered in 1990?|Robert Ouko
In what year was there an attempted coup against President Moi?|1982
In what year was Section 2A repealed to restore multiparty politics?|1991
Which coalition won the 2002 general election?|NARC
In what year was the Kenyan draft constitution rejected in a referendum?|2005
Who mediated the 2008 National Accord in Kenya?|Kofi Annan
Who was Kenya's Prime Minister from 2008 to 2013?|Raila Odinga
Who was the first Chief Justice under the 2010 Constitution?|Willy Mutunga
Who was Kenya's first female Chief Justice?|Martha Koome
In what year did the Supreme Court first annul a Kenyan presidential election?|2017
How many judges sit on Kenya's Supreme Court?|Seven
How many wards are there in Kenya?|1450
How many women representatives sit in the National Assembly?|47
How many nominated members sit in the National Assembly?|12
How many chapters does the 2010 Constitution of Kenya have?|18
Which chapter of the Constitution contains the Bill of Rights?|Chapter Four
Which chapter of the Constitution deals with leadership and integrity?|Chapter Six
What percentage of national votes must a presidential winner exceed?|50 percent plus one vote
In at least how many counties must a presidential winner get 25 percent?|24
What is Kenya's official language besides English?|Kiswahili
Which Kenyan city was the capital before Nairobi?|Mombasa
In what year did Nairobi become the capital of the protectorate?|1905
What does the Maasai phrase behind the name Nairobi mean?|Place of cool waters
Which railway was nicknamed the Lunatic Express?|The Uganda Railway
From which town did the man-eating lions of 1898 get their name?|Tsavo
Which engineer hunted the Man-Eaters of Tsavo?|John Henry Patterson
What was Eldoret informally called by early settlers?|Sixty Four
Which lake in Kenya is known as the Jade Sea?|Lake Turkana
What is the main river feeding Lake Turkana?|Omo River
Which Rift Valley lake is known for hot springs and geysers in Baringo County?|Lake Bogoria
Which Rift Valley lake near Magadi Road is mined for soda ash?|Lake Magadi
What is Kenya's second longest river?|Athi-Galana-Sabaki
Which geothermal area near Naivasha produces much of Kenya's electricity?|Olkaria
Which forest is the main remnant of the Guineo-Congolian rainforest in Kenya?|Kakamega Forest
Which coastal forest is home to the golden-rumped elephant shrew?|Arabuko Sokoke
Which hills in Taita Taveta are part of the Eastern Arc Mountains?|Taita Hills
What is the second highest mountain in Kenya?|Mount Elgon
Which mountain range lies along the east of the Central Rift and feeds Nairobi's water?|Aberdares
In which county is Mount Longonot mostly found?|Nakuru
Which Portuguese explorer erected a pillar at Malindi?|Vasco da Gama
In which county is the Vasco da Gama pillar?|Kilifi
Which sacred Mijikenda forests are a UNESCO World Heritage Site?|Kaya Forests
Which archaeological stone site in Migori is a UNESCO World Heritage Site?|Thimlich Ohinga
Near which lake was the Turkana Boy fossil found?|Lake Turkana
Which palaeontologist led the team that found Turkana Boy?|Richard Leakey
Which lioness was made famous by the book Born Free?|Elsa
Who wrote Born Free?|Joy Adamson
Who wrote the memoir Out of Africa?|Karen Blixen
Who wrote the novel Petals of Blood?|Ngugi wa Thiong'o
Which Kenyan wrote the memoir One Day I Will Write About This Place?|Binyavanga Wainaina
Which Kenyan wrote the novel Dust?|Yvonne Adhiambo Owuor
Who wrote the novel Coming to Birth?|Marjorie Oludhe Macgoye
Who wrote My Life in Crime?|John Kiriamiti
Which Kenyan poet and novelist wrote Going Down River Road?|Meja Mwangi
Which Kenyan film was the first selected to screen at Cannes, in 2018?|Rafiki
Who directed the film Rafiki?|Wanuri Kahiu
Which Kenyan was the first to win Olympic boxing gold, in 1988?|Robert Wangila
Who was the first Kenyan woman to win Olympic gold, in 2008?|Pamela Jelimo
Who was the first Kenyan to win an Olympic gold medal?|Naftali Temu
In which city did Kenya win its first Olympic gold, in 1968?|Mexico City
Which Kenyan woman was the first African woman to win the New York Marathon, in 1994?|Tegla Loroupe
Which Kenyan set a marathon world record in Chicago in 2023?|Kelvin Kiptum
Which Kenyan woman broke the marathon world record in Chicago in 2024?|Ruth Chepngetich
Which Kenyan football club is nicknamed K'Ogalo?|Gor Mahia
Which Kenyan football club is nicknamed Ingwe?|AFC Leopards
Which was the first East African football club to win a continental cup, in 1987?|Gor Mahia
In what year did the WRC Safari Rally return to Kenya?|2021
Which Kenyan musician sang Malaika famously in the 1960s?|Fadhili William
Which Kenyan benga legend led Shirati Jazz?|D. O. Misiani
Which Kenyan band made the song Jambo Bwana famous?|Them Mushrooms
Which Kenyan group sang Unbwogable?|Gidi Gidi Maji Maji
What is the Kenyan urban slang mixing Swahili and English?|Sheng
Which community is known for the isikuti dance?|Luhya
Which community plays the nyatiti lyre?|Luo
What is the Kalenjin fermented milk called?|Mursik
What is the Kikuyu dish of maize and beans called?|Githeri
Which coastal rice dish is cooked with spices and meat in one pot?|Pilau
Kapenguria is the headquarters of which county?|West Pokot
Maralal is the headquarters of which county?|Samburu
Wote is the headquarters of which county?|Makueni
Hola is the headquarters of which county?|Tana River
Kabarnet is the headquarters of which county?|Baringo
Rumuruti is the headquarters of which county?|Laikipia
Ol Kalou is the headquarters of which county?|Nyandarua
Kathwana is the headquarters of which county?|Tharaka Nithi
Mbale is the headquarters of which county?|Vihiga
Which county has the code 030?|Baringo
Which county has the code 042?|Kisumu
Which county has the code 032?|Nakuru
Which county has the code 022?|Kiambu
What is the county code of Kakamega?|037
What is the county code of Kisii?|045
What is the county code of Turkana?|023
In which year was the Nairobi Securities Exchange founded?|1954
What does KEBS stand for?|Kenya Bureau of Standards
What does NEMA stand for?|National Environment Management Authority
What does EACC stand for?|Ethics and Anti-Corruption Commission
What does ODPP stand for?|Office of the Director of Public Prosecutions
What does KNEC stand for?|Kenya National Examinations Council
Which was Kenya's first university?|University of Nairobi
Which was Kenya's second public university?|Moi University
In what year were plastic carrier bags banned in Kenya?|2017
What was Kenya's first satellite, launched in 2018?|1KUNS-PF
In what year was Kenya's first operational earth observation satellite, Taifa-1, launched?|2023
Which Kenyan tech platform for crisis mapping was born in 2008?|Ushahidi
What does the word Ushahidi mean?|Testimony
What is Kenya's technology hub nickname?|Silicon Savannah
Which planned technology city is being built at Konza?|Konza Technopolis
What is the capital of Mongolia?|Ulaanbaatar
What is the capital of New Zealand?|Wellington
What is the capital of Myanmar?|Naypyidaw
What is the capital of Kazakhstan?|Astana
What is the capital of Burundi's political government?|Gitega
What is the capital of Botswana?|Gaborone
What is the capital of Namibia?|Windhoek
What is the capital of Burkina Faso?|Ouagadougou
What is the capital of Madagascar?|Antananarivo
What is the capital of Eritrea?|Asmara
What is the capital of Chad?|N'Djamena
What is the capital of Mauritius?|Port Louis
What is the capital of Malawi?|Lilongwe
What is the capital of Angola?|Luanda
What is the capital of Mozambique?|Maputo
What is the capital of Somalia?|Mogadishu
What is the capital of South Sudan?|Juba
What is the capital of Gabon?|Libreville
What is the capital of Niger?|Niamey
What is the capital of Peru?|Lima
What is the capital of Norway?|Oslo
What is the capital of Vietnam?|Hanoi
Which is the only African country with Spanish as an official language?|Equatorial Guinea
Which African country has the most pyramids?|Sudan
Which is the deepest lake in Africa?|Lake Tanganyika
Which is the smallest country on mainland Africa?|The Gambia
Which is the smallest African country overall?|Seychelles
Which river flows through Baghdad?|Tigris
Which river flows through London?|Thames
Which river crosses the Equator twice?|Congo River
Which strait separates Africa from Europe?|Strait of Gibraltar
What is the deepest ocean trench?|Mariana Trench
Which is the largest island in the world?|Greenland
Which is the largest island off Africa?|Madagascar
What is the driest non-polar desert?|Atacama
Which country has the most time zones including overseas territories?|France
Which country has a non-rectangular national flag?|Nepal
In what year did Rwanda's genocide against the Tutsi take place?|1994
Who was the first Prime Minister of independent Ghana?|Kwame Nkrumah
Who was the first President of Tanzania?|Julius Nyerere
In what year did Tanganyika and Zanzibar unite?|1964
What was the name of Tanzania's policy of African socialism?|Ujamaa
Which Ethiopian emperor was deposed in 1974?|Haile Selassie
At which 1896 battle did Ethiopia defeat Italy?|Adwa
At which conference of 1884 to 1885 was Africa partitioned?|Berlin Conference
Who was the first woman elected president of an African country?|Ellen Johnson Sirleaf
In what year did South Sudan gain independence?|2011
In what year was the East African Community revived by treaty?|1999
In what year did the French Revolution begin?|1789
In what year did humans first land on the Moon?|1969
In what year did the Titanic sink?|1912
In what year was the United Nations founded?|1945
Which empire did Mansa Musa rule?|Mali Empire
Who was the first woman to win a Nobel Prize?|Marie Curie
Who developed the theory of general relativity?|Albert Einstein
Who discovered penicillin?|Alexander Fleming
Who is credited with inventing the practical telephone?|Alexander Graham Bell
Who proposed the three laws of motion?|Isaac Newton
Who wrote On the Origin of Species?|Charles Darwin
Who performed the first human heart transplant?|Christiaan Barnard
What is the chemical symbol for silver?|Ag
What is the chemical symbol for lead?|Pb
What is the chemical symbol for tin?|Sn
What is the chemical symbol for mercury?|Hg
What is the chemical symbol for tungsten?|W
What is the atomic number of carbon?|6
Which is the most abundant element in the universe?|Hydrogen
Which is the most abundant element in Earth's crust?|Oxygen
Which metal is liquid at room temperature?|Mercury
What is the SI unit of force?|Newton
What is the SI unit of electrical resistance?|Ohm
What is the SI unit of frequency?|Hertz
What is the pH of pure water at 25 degrees Celsius?|7
At what temperature are Celsius and Fahrenheit equal?|Minus 40
What is the smallest bone in the human body?|Stapes
What is the longest bone in the human body?|Femur
How many pairs of chromosomes do humans usually have?|23
Which part of the brain controls balance?|Cerebellum
Which blood cells help with clotting?|Platelets
Which blood group is the universal recipient?|AB positive
Which vitamin deficiency causes scurvy?|Vitamin C
Which vitamin deficiency causes rickets?|Vitamin D
Which organ makes bile?|Liver
How many hearts does an octopus have?|Three
What is a group of crows called?|A murder
What is a group of giraffes often called?|A tower
Which is the largest living reptile?|Saltwater crocodile
How many moons does Mars have?|Two
Which planet rotates on its side?|Uranus
Which is the largest moon in the solar system?|Ganymede
Which is Saturn's largest moon?|Titan
What is the closest star to Earth after the Sun?|Proxima Centauri
What galaxy is Earth in?|The Milky Way
What does HTML stand for?|HyperText Markup Language
What does HTTP stand for?|HyperText Transfer Protocol
What does SIM stand for in SIM card?|Subscriber Identity Module
What does GPS stand for?|Global Positioning System
Who created the Python programming language?|Guido van Rossum
Who created the Linux kernel?|Linus Torvalds
What is the binary of the number 10?|1010
How many bytes are in a kibibyte?|1024
What is the sum of the angles in a quadrilateral?|360
What is the next prime number after 31?|37
What is 12 squared plus 5 squared?|169
What is the Roman numeral MCMLXIII?|1963
How many sides does a dodecagon have?|12
How many squares are on a chessboard of 8 by 8 small squares?|64
Which chess piece can jump over others?|Knight
What is the maximum break in snooker without fouls?|147
How many players are on a water polo team in the pool?|Seven
How high is a basketball hoop in feet?|10
Which country has won the most men's FIFA World Cups?|Brazil
Which country hosted the first FIFA World Cup in 1930?|Uruguay
In which city were the first modern Olympics held in 1896?|Athens
Which Grand Slam tennis event is played on clay?|French Open
Which instrument has 88 keys?|Piano
Who composed The Four Seasons?|Vivaldi
Who painted The Starry Night?|Vincent van Gogh
Who sculpted David in Florence?|Michelangelo
Who wrote Animal Farm?|George Orwell
Who wrote Half of a Yellow Sun?|Chimamanda Ngozi Adichie
Which Nigerian was the first African Nobel Literature winner?|Wole Soyinka
Which Tanzanian-born writer won the 2021 Nobel Prize in Literature?|Abdulrazak Gurnah
Which fictional African nation is home to Black Panther?|Wakanda
What is the currency of Botswana?|Pula
What is the currency of Zambia?|Kwacha
What is the currency of Angola?|Kwanza
What is the currency of Morocco?|Dirham
What is the currency of Switzerland?|Swiss franc
What is the currency of India?|Rupee
What is the currency of China?|Renminbi (yuan)
What is the capital of Uganda?|Kampala
What is the capital of Zimbabwe?|Harare
What is the capital of Zambia?|Lusaka
What is the capital of Liberia?|Monrovia
What is the capital of Sierra Leone?|Freetown
What is the capital of Mali?|Bamako
What is the capital of Libya?|Tripoli
What is the capital of Tunisia?|Tunis
What is the capital of Algeria?|Algiers
What is the capital of Sudan?|Khartoum
What is the capital of Argentina?|Buenos Aires
What is the capital of Thailand?|Bangkok
What is the capital of South Korea?|Seoul
What is the capital of Portugal?|Lisbon
What is the capital of Greece?|Athens
What is the chemical formula of table salt?|NaCl
What is the chemical symbol for copper?|Cu
Which gas is used to fill party balloons so they float?|Helium
Which scale measures the hardness of minerals?|Mohs scale
Which instrument measures atmospheric pressure?|Barometer
Which instrument measures earthquakes?|Seismograph
What is the study of insects called?|Entomology
What is the study of birds called?|Ornithology
What is the study of fungi called?|Mycology
What is the process of a liquid turning into gas called?|Evaporation
What is the process of a solid turning directly into gas called?|Sublimation
Which part of a plant cell contains chlorophyll?|Chloroplast
Which is the largest internal organ of the human body?|Liver
Which animal is the largest on land?|African elephant
Which bird is known for flying backwards?|Hummingbird
How many degrees of longitude does Earth turn in one hour?|15
Which imaginary line is at zero degrees longitude?|Prime Meridian
Which line of latitude passes through Nanyuki?|The Equator
What is the largest hot desert in the world?|Sahara
Which is the longest mountain range on land?|Andes
Which sea has no coastline?|Sargasso Sea
How many stars are on the flag of the United States?|50
In Greek mythology, who is the king of the gods?|Zeus
Which wizard school does Harry Potter attend?|Hogwarts
How many players are on a basketball team on court?|Five
In tennis, what is a score of zero called?|Love
In golf, what is one stroke under par called?|Birdie
In football, how far is the penalty spot from goal in yards?|12
In which sport is the term checkmate used?|Chess
What is three quarters of 480?|360
What is the next number in the sequence 1, 1, 2, 3, 5, 8?|13
How many seconds are in one hour?|3600
How many years are in a millennium?|1000
How many cards are in a standard deck without jokers?|52
Which number is a dozen dozens?|144
Which is the only continent with no permanent residents?|Antarctica
What is the capital of Cuba?|Havana
"""


def run():
    games = {}
    for order, (name, seconds, secret) in enumerate(GAMES, Game.objects.count() + 1):
        game = Game.objects.filter(name__iexact=name).first()
        if not game:
            game = Game.objects.create(name=name, duration=seconds, secret=secret, order=order)
        games[name] = game

    game = games["Trivia"]
    have = set(Card.objects.filter(game=game).values_list("text", flat=True))
    new = []
    for line in TRIVIA.strip().splitlines():
        text, answer = line.split("|", 1)
        if text not in have:
            new.append(Card(game=game, text=text, answer=answer))
    random.shuffle(new)
    Card.objects.bulk_create(new)
    print(f"Added {len(new)} trivia cards. Trivia now has {Card.objects.filter(game=game).count()}.")


with transaction.atomic():
    run()