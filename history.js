/*
  HEAVYMUSIX: TODAY IN METAL HISTORY
  Keyed by month-day ("11-15"). Each entry: year, type, text (our own words), band (key in show/bands.json, optional), source.
  Types: "Album", "Born", "Event", "Formed", "Remembering".
  The morning task adds new, fact-checked entries every day (each date confirmed on two pages). Never invent; never copy text.
*/
var HISTORY = {
  "11-15": [
    {year: 1983, type: "Album", text: "Ozzy Osbourne releases his third solo album, \"Bark at the Moon\", his first with guitarist Jake E. Lee. It goes on to triple platinum in the US.", band: "ozzy-osbourne", source: "ozzy.com, Loudwire"},
    {year: 1999, type: "Event", text: "The night before \"Issues\" comes out, Korn play the whole album live at the Apollo Theater in Harlem, New York.", band: "", source: "WGRD / Loudwire"}
  ],
  "11-16": [
    {year: 1999, type: "Album", text: "Korn release their fourth album, \"Issues\", which sells more than 500,000 copies in its first week.", band: "", source: "Loudwire, Metal Injection"}
  ],
  "11-17": [
    {year: 1986, type: "Album", text: "Los Angeles thrashers Dark Angel release \"Darkness Descends\", a breakneck thrash classic.", band: "", source: "This Day in Metal, I Love Heavy Metal Radio"},
    {year: 2014, type: "Album", text: "Swedish death metal supergroup Bloodbath release \"Grand Morbid Funeral\", their first album with Paradise Lost singer Nick Holmes.", band: "", source: "This Day in Metal, I Love Heavy Metal Radio"},
    {year: 2017, type: "Album", text: "Cavalera Conspiracy, the band of Max and Iggor Cavalera, release their fourth album, \"Psychosis\".", band: "", source: "Loudwire, I Love Heavy Metal Radio"}
  ],
  "11-18": [
    {year: 1988, type: "Album", text: "Manowar release \"Kings of Metal\", the album that gave the world \"Hail and Kill\" and \"Blood of the Kings\".", band: "", source: "This Day in Metal, I Love Heavy Metal Radio"},
    {year: 1997, type: "Album", text: "Metallica release \"Reload\", the companion to 1996's \"Load\", featuring \"The Memory Remains\" and \"Fuel\".", band: "metallica", source: "Ultimate Classic Rock, This Day in Metal"},
    {year: 2016, type: "Album", text: "Metallica release \"Hardwired... to Self-Destruct\", their first album in eight years, featuring \"Moth Into Flame\".", band: "metallica", source: "I Love Heavy Metal Radio"},
    {year: 1949, type: "Born", text: "Happy birthday to Herman Rarebell, longtime drummer of Scorpions through their 1970s and 1980s peak.", band: "", source: "I Love Heavy Metal Radio, Scorpions history"},
    {year: 1985, type: "Album", text: "German power metal pioneers Helloween release their debut album, \"Walls of Jericho\", with Kai Hansen on vocals and guitar.", band: "", source: "This Day in Metal, I Love Heavy Metal Radio"}
  ],
  "11-19": [
    {year: 2021, type: "Album", text: "Exodus release \"Persona Non Grata\", their first studio album since 2014 and their second since Steve \"Zetro\" Souza's return.", band: "exodus", source: "This Day in Metal, I Love Heavy Metal Radio"},
    {year: 2021, type: "Album", text: "German tech-death band Obscura release \"A Valediction\" on Nuclear Blast, with guitarist Christian Münzer and fretless bassist Jeroen Paul Thesseling back in the lineup.", band: "", source: "This Day in Metal, Wikipedia"},
    {year: 2021, type: "Album", text: "Denver doom band Khemmis release their fourth album, \"Deceiver\".", band: "", source: "This Day in Metal, Wikipedia"},
    {year: 2013, type: "Album", text: "Chastain release \"Surrender To No One\", marking singer Leather Leone's return to the band 20 years after she left.", band: "", source: "This Day in Metal, I Love Heavy Metal Radio"},
    {year: 2007, type: "Album", text: "German power metal band Gamma Ray release \"Land of the Free II\", their ninth studio album, recorded at Kai Hansen's High Gain Studio in Hamburg.", band: "", source: "This Day in Metal, Wikipedia"}
  ],
  "11-20": [
    {year: 1973, type: "Album", text: "Alice Cooper release \"Muscle of Love\", the original band's seventh and last studio album together for decades.", band: "", source: "This Day in Metal, Wikipedia"},
    {year: 1989, type: "Album", text: "German thrash band Paradox release their second album, \"Heresy\", a concept record about the Albigensian Crusade, on Roadrunner.", band: "", source: "This Day in Metal, Wikipedia"},
    {year: 1990, type: "Album", text: "Cinderella release their third album, \"Heartbreak Station\", featuring \"Shelter Me\" and the title track.", band: "", source: "This Day in Metal, Wikipedia"},
    {year: 2007, type: "Album", text: "Former Skid Row singer Sebastian Bach releases his solo album \"Angel Down\".", band: "", source: "This Day in Metal, Blabbermouth"},
    {year: 2020, type: "Album", text: "Swedish melodic death metal veterans Dark Tranquillity release \"Moment\" on Century Media.", band: "", source: "This Day in Metal, Wikipedia"}
  ],
  "11-21": [
    {year: 1981, type: "Album", text: "Japanese heavy metal band Loudness release their debut album, \"The Birthday Eve\", in Japan only on Nippon Columbia, with Minoru Niihara on vocals and Akira Takasaki on guitar.", band: "", source: "This Day in Metal, Wikipedia"},
    {year: 1991, type: "Album", text: "Chicago death metal band Broken Hope release their debut album, \"Swamped in Gore\", on Grind Core Records.", band: "", source: "This Day in Metal, Metal Kingdom"},
    {year: 2003, type: "Album", text: "Korn release \"Take a Look in the Mirror\", the last album by the original five-piece lineup; it reached No. 9 on the Billboard 200.", band: "", source: "This Day in Metal, Wikipedia"},
    {year: 2006, type: "Album", text: "Killswitch Engage release \"As Daylight Dies\" on Roadrunner, featuring \"My Curse\" and their cover of Dio's \"Holy Diver\"; it later went platinum.", band: "", source: "This Day in Metal, Wikipedia"}
  ],
  "11-22": [
    {year: 1962, type: "Born", text: "Jim Matheos is born in Westfield, Massachusetts. He is the main songwriter of progressive metal band Fates Warning and the only member who has been there the whole time.", band: "", source: "Wikipedia, I Love Heavy Metal Radio"},
    {year: 1985, type: "Album", text: "Dokken release \"Under Lock and Key\" on Elektra; it reached No. 32 on the Billboard 200 and later went platinum.", band: "", source: "Wikipedia, I Love Heavy Metal Radio"},
    {year: 1999, type: "Album", text: "Finnish power metal band Sonata Arctica release their debut album, \"Ecliptica\", on Spinefarm; it went gold in Finland.", band: "", source: "Wikipedia, I Love Heavy Metal Radio"},
    {year: 2011, type: "Album", text: "US heavy metal band Riot release \"Immortal Soul\" in North America on SPV/Steamhammer.", band: "", source: "Wikipedia, I Love Heavy Metal Radio"},
    {year: 2013, type: "Album", text: "Italian symphonic power metal band Rhapsody of Fire release \"Dark Wings of Steel\" in Europe on AFM Records.", band: "", source: "Wikipedia, Blabbermouth"}
  ],
  "11-23": [
    {year: 1972, type: "Born", text: "Chris Adler is born. He drummed for Lamb of God from 1994 to 2019 and played on Megadeth's \"Dystopia\".", band: "lamb-of-god", source: "This Day In Metal, Wikipedia"},
    {year: 1987, type: "Album", text: "Black Sabbath release \"The Eternal Idol\" in the UK on Vertigo, their first album with singer Tony Martin.", band: "black-sabbath", source: "This Day In Metal, black-sabbath.com"},
    {year: 1988, type: "Album", text: "Candlemass release \"Ancient Dreams\", on Active Records.", band: "", source: "This Day In Metal, Metal Music Archives"},
    {year: 1988, type: "Album", text: "Meliah Rage release their debut album, \"Kill to Survive\".", band: "", source: "This Day In Metal, Metal Music Archives"},
    {year: 1989, type: "Album", text: "Nuclear Assault release \"Handle With Care\" on In-Effect Records.", band: "", source: "This Day In Metal, Metal Music Archives"},
    {year: 1993, type: "Album", text: "Metallica release \"Live Shit: Binge & Purge\", their first live album, as a box set on Elektra.", band: "metallica", source: "This Day In Metal, Wikiwand"},
    {year: 2010, type: "Album", text: "After The Burial release \"In Dreams\" on Sumerian Records.", band: "after-the-burial", source: "This Day In Metal, Metal Music Archives"},
    {year: 2012, type: "Album", text: "Destruction release \"Spiritual Genocide\" on Nuclear Blast, marking their 30th anniversary.", band: "", source: "This Day In Metal, Wikipedia"}
  ],
  "11-24": [
    {year: 1991, type: "Remembering", text: "KISS drummer Eric Carr dies at 41. He played with KISS from 1980 to 1991.", band: "", source: "Wikipedia, Ultimate Classic Rock"},
    {year: 1998, type: "Album", text: "Metallica release the covers album \"Garage Inc.\" on Elektra.", band: "metallica", source: "This Day In Metal, Wikipedia"},
    {year: 2003, type: "Album", text: "Iron Maiden release \"Rainmaker\", the second single from \"Dance of Death\"; it reached No. 13 in the UK.", band: "iron-maiden", source: "Wikipedia, IronMaiden.com"},
    {year: 2010, type: "Album", text: "Dark Moor release their eighth album, \"Ancestral Romance\", on Scarlet Records.", band: "", source: "Wikipedia, Metal Music Archives"}
  ],
  "11-25": [
    {year: 1972, type: "Born", text: "Lamb of God guitarist Mark Morton is born in Williamsburg, Virginia.", band: "lamb-of-god", source: "Wikipedia, This Day In Metal"},
    {year: 1989, type: "Event", text: "Alice Cooper's \"Poison\", the lead single from \"Trash\", peaks at No. 7 on the Billboard Hot 100, his last US top-ten single.", band: "", source: "Metal Shop Radio, Metal Odyssey"},
    {year: 1990, type: "Event", text: "Judas Priest's \"Painkiller\" tour, with Megadeth and Testament on the North American leg, plays the Omaha Civic Auditorium.", band: "judas-priest", source: "Wikipedia, Metal Shop Radio"},
    {year: 2007, type: "Remembering", text: "Quiet Riot singer Kevin DuBrow is found dead at his Las Vegas home, aged 52.", band: "", source: "Blabbermouth, Wikipedia"},
    {year: 2014, type: "Album", text: "Ireland's Primordial release their eighth album, \"Where Greater Men Have Fallen\", on Metal Blade.", band: "", source: "Wikipedia, The Obelisk"}
  ],
  "11-26": [
    {year: 1983, type: "Event", text: "Quiet Riot's \"Metal Health\" reaches No. 1 on the Billboard 200, the first heavy metal album to top that chart.", band: "", source: "WCSX, Metal Odyssey"},
    {year: 1983, type: "Event", text: "Black Sabbath's \"Born Again\" tour, with Quiet Riot opening, plays the Arizona Veterans Memorial Coliseum in Phoenix.", band: "black-sabbath", source: "Metal Odyssey, Black-Sabbath.com"},
    {year: 1982, type: "Album", text: "Led Zeppelin release \"Coda\", their final studio album, on Swan Song. It reaches No. 4 in the UK and No. 6 in the US.", band: "", source: "WCSX, Wikipedia"},
    {year: 2002, type: "Album", text: "System of a Down release their third album, \"Steal This Album!\", produced by Rick Rubin and Daron Malakian.", band: "", source: "iHeartRadio, Wikipedia"}
  ],
  "11-27": [
    {year: 1942, type: "Born", text: "Jimi Hendrix is born in Seattle. His guitar sound helped lay the ground for hard rock and heavy metal.", band: "", source: "Metal Odyssey, History.com"},
    {year: 1962, type: "Born", text: "Charlie Benante, Anthrax's drummer since 1983, is born in the Bronx, New York.", band: "anthrax", source: "Metal Shop Radio, Wikipedia"},
    {year: 1962, type: "Born", text: "Mike Bordin is born. The Faith No More drummer also spent years behind the kit for Ozzy Osbourne.", band: "", source: "Metal Shop Radio, Wikipedia"},
    {year: 1963, type: "Born", text: "Dave Prichard, co-founder and lead guitarist of Armored Saint, is born. He played with the band until his death in 1990.", band: "", source: "Metal Shop Radio, Wikipedia"},
    {year: 1982, type: "Album", text: "Ozzy Osbourne's double live album \"Talk of the Devil\" (\"Speak of the Devil\" in the US) is on the UK albums chart, where it reaches No. 21.", band: "ozzy-osbourne", source: "Metal Odyssey, Metal Shop Radio"}
  ],
  "11-28": [
    {year: 1962, type: "Born", text: "Matt Cameron is born in San Diego, California. He drummed on every Soundgarden studio album and later spent years in Pearl Jam.", band: "", source: "Wikipedia, Brave Words"},
    {year: 1971, type: "Born", text: "Gylve \"Fenriz\" Nagell is born in Norway. The Darkthrone drummer and songwriter helped shape the sound of Norwegian black metal.", band: "", source: "Wikipedia, Brave Words"},
    {year: 1975, type: "Born", text: "Sigurd \"Satyr\" Wongraven, founder, singer and guitarist of Satyricon, is born in Oslo, Norway.", band: "", source: "Wikipedia, Brave Words"},
    {year: 2014, type: "Album", text: "AC/DC release \"Rock or Bust\" in Australia, New Zealand and parts of Europe, their first album without founding guitarist Malcolm Young. It hit No. 1 in 12 countries.", band: "", source: "Brave Words, Sony Music press release"}
  ],
  "11-29": [
    {year: 1982, type: "Event", text: "Metallica play their first headlining show in San Francisco, with Exodus, featuring future Metallica guitarist Kirk Hammett, opening. A recording of the night became the \"Metal Up Your Ass\" live demo.", band: "metallica", source: "I Love Heavy Metal Radio, Metal Odyssey"},
    {year: 1993, type: "Album", text: "Motörhead release \"Bastards\", their eleventh studio album.", band: "", source: "I Love Heavy Metal Radio, This Day in Metal"},
    {year: 2013, type: "Album", text: "American heavy metal band Benedictum release their fourth album, \"Obey\".", band: "", source: "I Love Heavy Metal Radio, This Day in Metal"},
    {year: 2019, type: "Album", text: "San Diego's Cattle Decapitation release \"Death Atlas\" on Metal Blade Records.", band: "cattle-decapitation", source: "Wikipedia, Blabbermouth"}
  ],
  "11-30": [
    {year: 1945, type: "Born", text: "Roger Glover is born near Brecon, Wales. He became the bassist of Deep Purple and also played in Rainbow.", band: "", source: "Wikipedia, I Love Heavy Metal Radio"},
    {year: 1985, type: "Album", text: "Texas progressive metal band Watchtower release their debut album, \"Energetic Disassembly\", their only album with singer Jason McMaster.", band: "watchtower", source: "Wikipedia, I Love Heavy Metal Radio"},
    {year: 1994, type: "Album", text: "Bay Area thrash band Forbidden release their third album, \"Distortion\", on GUN Records.", band: "forbidden", source: "Wikipedia, I Love Heavy Metal Radio"},
    {year: 1997, type: "Album", text: "Shadows Fall release their debut album, \"Somber Eyes to the Sky\", their only studio album with singer Philip Labonte.", band: "", source: "Wikipedia, I Love Heavy Metal Radio"}
  ],
  "12-01": [
    {year: 1957, type: "Born", text: "Guitarist Chris Poland is born in Dunkirk, New York. He later played lead guitar in Megadeth.", band: "megadeth", source: "I Love Heavy Metal Radio, Wikipedia"},
    {year: 1973, type: "Album", text: "Black Sabbath release their fifth studio album, \"Sabbath Bloody Sabbath\".", band: "black-sabbath", source: "Loudwire, This Day in Metal"},
    {year: 1975, type: "Album", text: "Black Sabbath's compilation \"We Sold Our Soul for Rock 'n' Roll\" comes out in the UK; the U.S. release follows in February 1976.", band: "black-sabbath", source: "This Day in Metal, Black-Sabbath.com"},
    {year: 1989, type: "Album", text: "Savatage release \"Gutter Ballet\" on Atlantic Records, produced by Paul O'Neill.", band: "", source: "This Day in Metal, Wikipedia"},
    {year: 1993, type: "Remembering", text: "Ray Gillen, singer of Badlands who also fronted Black Sabbath for a time from 1986, dies in New York City at 34.", band: "", source: "I Love Heavy Metal Radio, Wikipedia"},
    {year: 2017, type: "Album", text: "Morbid Angel release their ninth album, \"Kingdoms Disdained\", Steve Tucker's first with the band since 2003's \"Heretic\".", band: "", source: "Decibel, Wikipedia"}
  ],
  "12-02": [
    {year: 1960, type: "Born", text: "Rick Savage, bassist of Def Leppard, is born in Sheffield, England.", band: "", source: "Wikipedia, Def Leppard official site"},
    {year: 1985, type: "Album", text: "British band Demon release \"Heart of Our Time\" on Clay Records.", band: "", source: "This Day in Metal, Metal Music Archives"},
    {year: 2003, type: "Event", text: "Alice Cooper receives his star on the Hollywood Walk of Fame, at 7000 Hollywood Boulevard, in front of about 300 fans.", band: "", source: "Blabbermouth, Hollywood Walk of Fame"},
    {year: 2014, type: "Album", text: "AC/DC's \"Rock or Bust\" comes out in the U.S. on Columbia Records.", band: "", source: "This Day in Metal, Sony Music"}
  ],
  "12-03": [
    {year: 1948, type: "Born", text: "Ozzy Osbourne, the voice of Black Sabbath and the Prince of Darkness, is born in Birmingham, England.", band: "ozzy-osbourne", source: "Britannica, Metal Odyssey"},
    {year: 1980, type: "Event", text: "Ace Frehley plays his last KISS show of his first run with the band, at Western Springs Stadium in Auckland, New Zealand.", band: "", source: "Ultimate Classic Rock, Metal Odyssey"},
    {year: 1983, type: "Album", text: "Slayer release their debut album \"Show No Mercy\" on Metal Blade, paid for by the band themselves.", band: "slayer", source: "This Day in Metal, Wikipedia"}
  ],
  "12-04": [
    {year: 1976, type: "Remembering", text: "Guitarist Tommy Bolin, who replaced Ritchie Blackmore in Deep Purple and earlier played in the James Gang, dies in Miami at 25.", band: "", source: "Wikipedia, Metal Odyssey"},
    {year: 1977, type: "Album", text: "Scorpions release their fifth album, \"Taken by Force\", on RCA, the first with drummer Herman Rarebell and the last with guitarist Uli Jon Roth.", band: "", source: "Scorpions official site, This Day in Metal"},
    {year: 1980, type: "Event", text: "Led Zeppelin announce they are breaking up after the death of drummer John Bonham, saying they could not continue as they were.", band: "", source: "Ultimate Classic Rock, Metal Odyssey"},
    {year: 1990, type: "Album", text: "Germany's Rage release their sixth album, \"Reflections of a Shadow\", on Noise Records.", band: "", source: "Wikipedia, Metal Music Archives"}
  ],
  "12-05": [
    {year: 1960, type: "Born", text: "Jack Russell, the voice of Great White on \"Once Bitten\" and \"Twice Shy\", is born in Montebello, California.", band: "", source: "Songfacts, Wikipedia"},
    {year: 1983, type: "Album", text: "Accept release \"Balls to the Wall\" on RCA, their first album to chart in the US and their only one to go gold there.", band: "accept", source: "This Day in Metal, Wikipedia"},
    {year: 2025, type: "Album", text: "Norway's Blood Red Throne release their twelfth album, \"Siltskin\", on Soulseller Records.", band: "", source: "Chaoszine, Loudwire"},
    {year: 2025, type: "Album", text: "TesseracT release \"Radar\", a concert film and live album of their sold-out Radar Festival 2024 set in Manchester, on Kscope.", band: "", source: "Everblack, Loudwire"}
  ],
  "12-06": [
    {year: 1956, type: "Born", text: "Randy Rhoads is born. The Quiet Riot co-founder went on to play guitar and co-write Ozzy Osbourne's first two solo albums, \"Blizzard of Ozz\" and \"Diary of a Madman\", before his death in 1982.", band: "ozzy-osbourne", source: "This Day in Metal, Top Tune Tales"},
    {year: 1994, type: "Album", text: "Symphony X release their self-titled debut album on Zero Corporation in Japan.", band: "symphony-x", source: "This Day in Metal, Wikipedia"},
    {year: 1997, type: "Event", text: "Metallica's \"Reload\" is the No. 1 album in the United States.", band: "metallica", source: "iHeartRadio, Top Tune Tales"},
    {year: 2005, type: "Album", text: "Korn release \"See You on the Other Side\", their first album without founding guitarist Brian \"Head\" Welch. It debuts at No. 3 in the US.", band: "", source: "This Day in Metal, Wikipedia, iHeartRadio"}
  ],
  "12-07": [
    {year: 1954, type: "Born", text: "Barry Purkis, the masked drummer known as Thunderstick, is born in England. He played a handful of shows with Iron Maiden in 1977 and 1978, then drummed on Samson's first three albums.", band: "", source: "Metal Shop Radio, Wikipedia"},
    {year: 1986, type: "Born", text: "Guitarist Nita Strauss is born in Los Angeles. Her solo albums are \"Controlled Chaos\" (2018) and \"The Call of the Void\" (2023).", band: "", source: "Metal Shop Radio, Wikipedia"},
    {year: 2010, type: "Event", text: "Judas Priest announce the \"Epitaph\" tour, billed as their final world tour, starting at Sweden Rock Festival in June 2011.", band: "judas-priest", source: "Metal Shop Radio, Hennemusic"},
    {year: 2018, type: "Album", text: "Metal Church release their twelfth studio album, \"Damned If You Do\", on Rat Pak Records, with Mike Howe on vocals.", band: "metal-church", source: "Metal Shop Radio, Wikipedia"}
  ],
  "12-08": [
    {year: 1962, type: "Born", text: "Guitarist Marty Friedman is born in Washington, D.C. After Cacophony with Jason Becker, he played lead guitar in Megadeth from 1990 to 2000.", band: "megadeth", source: "Wikipedia, Last.fm"},
    {year: 1973, type: "Born", text: "Corey Taylor is born in Des Moines, Iowa. He is the singer of Slipknot and a co-founder of Stone Sour.", band: "slipknot", source: "Wikipedia, National Today"},
    {year: 2004, type: "Remembering", text: "Darrell \"Dimebag\" Abbott, Pantera's guitarist, is killed at 38 while playing with Damageplan at the Alrosa Villa in Columbus, Ohio. Crew member Jeffery Thompson, club worker Erin Halk and fan Nathan Bray also lose their lives.", band: "pantera", source: "Blabbermouth, Ultimate Classic Rock"},
    {year: 2013, type: "Event", text: "Metallica play \"Freeze 'Em All\" in a dome at Argentina's Carlini Base in Antarctica, for about 120 people listening through headphones. It makes them the first band to play all seven continents, all in one year.", band: "metallica", source: "Wikipedia, Loudwire"}
  ],
  "12-09": [
    {year: 1946, type: "Born", text: "Dennis Dunaway is born in Cottage Grove, Oregon. As the original Alice Cooper bassist he co-wrote \"I'm Eighteen\" and \"School's Out\", and joined the Rock and Roll Hall of Fame with his bandmates in 2011. He grew up in Phoenix, Arizona, where he started the band with Vince Furnier and Glen Buxton at Cortez High School.", band: "", source: "Wikipedia, I Love Heavy Metal Radio, Phoenix New Times, Sick Things UK"},
    {year: 1976, type: "Album", text: "Y&T, then called Yesterday and Today, release their self-titled debut album.", band: "", source: "This Day in Metal, I Love Heavy Metal Radio"},
    {year: 2002, type: "Album", text: "Sacrificium release their debut album \"Cold Black Piece of Flesh\".", band: "", source: "This Day in Metal, I Love Heavy Metal Radio"},
    {year: 2021, type: "Event", text: "Arch Enemy release \"House of Mirrors\", another new single, a day after its radio premiere on SiriusXM's Liquid Metal.", band: "arch-enemy", source: "Blabbermouth, Dark Art Conspiracy"}
  ],
  "12-10": [
    {year: 1959, type: "Born", text: "Wolf Hoffmann is born in Mainz, West Germany. Accept's guitarist since 1976, he has played in every lineup of the band and co-wrote most of its songs.", band: "accept", source: "Wikipedia, I Love Heavy Metal Radio"},
    {year: 1967, type: "Born", text: "Messiah Marcolin is born in Ronneby, Sweden. The robed singer fronted Candlemass on \"Nightfall\", \"Ancient Dreams\" and \"Tales of Creation\".", band: "", source: "Wikipedia, I Love Heavy Metal Radio"},
    {year: 1967, type: "Born", text: "Guitarist Shannon Hamm is born. He played on Death's final album \"The Sound of Perseverance\" (1998) and on Control Denied's \"The Fragile Art of Existence\" (1999).", band: "death", source: "Wikipedia, I Love Heavy Metal Radio"},
    {year: 2007, type: "Event", text: "Led Zeppelin play their first full concert in 19 years at London's O2 Arena, a tribute to Atlantic Records founder Ahmet Ertegun, with Jason Bonham on drums in place of his late father John.", band: "", source: "Wikipedia, Metal Odyssey"}
  ],
  "12-11": [
    {year: 1956, type: "Born", text: "Stevie Young is born in Glasgow, Scotland. The nephew of Angus and Malcolm Young filled in for Malcolm on AC/DC's 1988 US tour, then joined the band for good in 2014, starting with \"Rock or Bust\".", band: "", source: "Wikipedia, Brave Words"},
    {year: 1958, type: "Born", text: "Nikki Sixx is born Frank Carlton Serafino Feranna Jr. in San Jose, California. He co-founded Mötley Crüe and wrote many of their biggest songs on bass.", band: "", source: "Wikiwand, Brave Words"},
    {year: 1981, type: "Born", text: "Zacky Vengeance is born in Olympia, Washington. He started Avenged Sevenfold with M. Shadows and The Rev at Huntington Beach High School and has played rhythm guitar in the band ever since.", band: "", source: "Wikipedia, Brave Words"},
    {year: 2015, type: "Event", text: "Motörhead play their final concert, at Berlin's Max-Schmeling-Halle. Lemmy Kilmister died 17 days later, on December 28, 2015.", band: "", source: "Brave Words, Vanyaland"}
  ],
  "12-12": [
    {year: 1953, type: "Born", text: "Dave Meniketti is born in Oakland, California. The singer and lead guitarist of Y&T is the last member left from the band's classic 1974-1986 lineup.", band: "", source: "Wikipedia, I Love Heavy Metal Radio"},
    {year: 1953, type: "Born", text: "Bruce Kulick is born in Brooklyn, New York. He played lead guitar in Kiss from 1984 to 1996, through the non-makeup years.", band: "", source: "Wikipedia, I Love Heavy Metal Radio"},
    {year: 1999, type: "Album", text: "Dark Moor release their debut album \"Shadowland\" on Arise Records, with Elisa Martin on vocals.", band: "", source: "Wikipedia, I Love Heavy Metal Radio"},
    {year: 2014, type: "Event", text: "U.D.O. release \"Decadent\" as a single, the title track and first taste of the band's 15th studio album.", band: "", source: "Wikipedia, I Love Heavy Metal Radio"}
  ],
  "12-13": [
    {year: 1968, type: "Born", text: "Morgan Rose is born in Atlanta, Georgia. He co-founded Sevendust and has been their drummer ever since.", band: "", source: "Wikipedia, Explosion"},
    {year: 1970, type: "Born", text: "Joel Hoekstra is born in Iowa City, Iowa. He has played guitar in Night Ranger since 2008 and Whitesnake since 2014, and toured with Trans-Siberian Orchestra.", band: "", source: "Wikipedia, I Love Heavy Metal Radio"},
    {year: 2001, type: "Remembering", text: "Chuck Schuldiner, founder, singer and guitarist of Death, dies of a brain tumor in Florida at 34. He started the band in 1983 and led it from \"Scream Bloody Gore\" to \"The Sound of Perseverance\".", band: "death", source: "Loudwire, Wikipedia"},
    {year: 2017, type: "Remembering", text: "Warrel Dane, the voice of Sanctuary and Nevermore, dies of a heart attack in São Paulo, Brazil, at 56, while recording his second solo album there.", band: "", source: "Blabbermouth, Wikipedia"}
  ],
  "12-14": [
    {year: 1942, type: "Born", text: "Dick Wagner is born in Oelwein, Iowa. The guitarist co-wrote much of Alice Cooper's \"Welcome to My Nightmare\", including \"Only Women Bleed\", and played on many Cooper albums. He died in the Phoenix area of Arizona in 2014.", band: "", source: "Wikipedia, Blabbermouth, I Love Heavy Metal Radio"},
    {year: 1949, type: "Born", text: "Cliff Williams is born in Romford, England. He joined AC/DC on bass in 1977.", band: "", source: "Wikipedia, I Love Heavy Metal Radio"},
    {year: 1973, type: "Born", text: "Tom S. Englund is born in Sweden. He founded Evergrey and is still its singer, guitarist and main songwriter.", band: "", source: "Wikipedia, I Love Heavy Metal Radio"},
    {year: 2004, type: "Remembering", text: "Thousands of fans gather at the Arlington Convention Center in Texas for a public memorial to Pantera's Dimebag Darrell, with tributes from Eddie Van Halen, Zakk Wylde and Jerry Cantrell.", band: "pantera", source: "Blabbermouth, I Love Heavy Metal Radio"}
  ],
  "12-15": [
    {year: 1946, type: "Born", text: "Carmine Appice is born in New York City. The drummer made his name with Vanilla Fudge and Cactus, and later played with Ozzy Osbourne, Rod Stewart, King Kobra and Blue Murder.", band: "", source: "Wikipedia, iHeartRadio"},
    {year: 1962, type: "Born", text: "Jean-Yves \"Blacky\" Thériault is born in Jonquière, Quebec. He played bass in Canada's Voivod.", band: "", source: "I Love Heavy Metal Radio, Born Glorious"},
    {year: 1962, type: "Born", text: "Tim Gaines is born. He was Stryper's longtime bassist.", band: "", source: "I Love Heavy Metal Radio, iHeartRadio"},
    {year: 1978, type: "Born", text: "Mark Jansen is born in Reuver, Netherlands. He co-founded After Forever, then started Epica in 2002 and MaYaN in 2010.", band: "", source: "Wikipedia, I Love Heavy Metal Radio"},
    {year: 2023, type: "Album", text: "Therion release \"Leviathan III\" on Napalm Records, the final part of their Leviathan trilogy.", band: "", source: "Wikipedia, All About The Rock, I Love Heavy Metal Radio"}
  ],
  "12-16": [
    {year: 1961, type: "Born", text: "André Andersen is born in Moscow. The keyboardist founded Denmark's Royal Hunt.", band: "", source: "Wikipedia, I Love Heavy Metal Radio"},
    {year: 1969, type: "Born", text: "Marios Iliopoulos is born in Thessaloniki, Greece. He founded Nightrage with fellow Greek guitarist Gus G.", band: "", source: "Wikipedia, I Love Heavy Metal Radio"},
    {year: 1986, type: "Event", text: "Metallica's Damage, Inc. Tour plays the Edmonton Convention Centre in Canada.", band: "metallica", source: "Wikipedia, I Love Heavy Metal Radio"},
    {year: 2016, type: "Album", text: "Nightwish release the live set \"Vehicle of Spirit\" in Europe on Nuclear Blast, with two full 2015 shows from Tampere and London's Wembley Arena.", band: "", source: "Wikipedia, Blabbermouth"}
  ],
  "12-17": [
    {year: 2010, type: "Album", text: "Germany's Tankard release \"Vol(l)ume 14\" on AFM Records, their fourteenth studio album of beer-soaked thrash.", band: "", source: "Blabbermouth, I Love Heavy Metal Radio"},
    {year: 2010, type: "Album", text: "Dutch death metal band Sinister release \"Legacy of Ashes\" on Massacre Records.", band: "", source: "Wikipedia, Metal Express Radio"},
    {year: 2011, type: "Event", text: "Rob Halford sings \"Breaking The Law\" and \"You've Got Another Thing Comin'\" at Alice Cooper's 11th Christmas Pudding charity show at the Comerica Theatre in Phoenix, Arizona.", band: "judas-priest", source: "Blabbermouth, Loudwire"},
    {year: 2014, type: "Album", text: "Brazil's Angra release \"Secret Garden\" in Japan, their first album with singer Fabio Lione. Simone Simons and Doro Pesch are guests.", band: "", source: "Wikipedia, I Love Heavy Metal Radio"}
  ],
  "12-18": [
    {year: 1950, type: "Born", text: "Randy Castillo is born in Albuquerque, New Mexico. He drummed for Lita Ford, for Ozzy Osbourne on \"The Ultimate Sin\", \"No Rest for the Wicked\" and \"No More Tears\", and later for Mötley Crüe.", band: "ozzy-osbourne", source: "Blabbermouth, Wikipedia"},
    {year: 1954, type: "Born", text: "Uli Jon Roth is born in Düsseldorf, Germany. He was the Scorpions' lead guitarist from 1973 to 1978 and later became known for his Sky Guitars, with extra frets to reach violin-high notes.", band: "", source: "Wikipedia, This Day in Metal"},
    {year: 1972, type: "Born", text: "Raymond Herrera is born in Los Angeles. He co-founded Fear Factory and played drums on their 1992 debut \"Soul of a New Machine\".", band: "fear-factory", source: "Wikipedia, This Day in Metal"},
    {year: 1991, type: "Album", text: "Deceased release their debut album \"Luck of the Corpse\".", band: "", source: "This Day in Metal, I Love Heavy Metal Radio"},
    {year: 2015, type: "Album", text: "Baroness release \"Purple\", their fourth album, on Abraxan Hymns. Dave Fridmann produced it, and singer John Baizley made the cover art.", band: "", source: "Blabbermouth, This Day in Metal"}
  ],
  "12-19": [
    {year: 1947, type: "Born", text: "Jimmy Bain is born in Newtonmore, Scotland. He played bass in Rainbow and then in Dio, and later in Last in Line. He died in 2016.", band: "dio", source: "Wikipedia, I Love Heavy Metal Radio"},
    {year: 2001, type: "Event", text: "Judas Priest record \"Live in London\" at Brixton Academy, their last live album with Tim \"Ripper\" Owens on vocals. It came out in 2003.", band: "judas-priest", source: "Wikipedia, I Love Heavy Metal Radio"},
    {year: 2008, type: "Album", text: "Germany's Tankard release \"Thirst\", their 13th studio album, on AFM Records.", band: "", source: "Wikipedia, I Love Heavy Metal Radio"},
    {year: 2025, type: "Event", text: "Amorphis release \"Crowned in Crimson\", their theme song for the Finnish film \"Son of Revenge: The Story of Kalevala\".", band: "", source: "Blabbermouth, Chaoszine"}
  ],
  "12-20": [
    {year: 1945, type: "Born", text: "Peter Criss is born in Brooklyn, New York. He was the original drummer of Kiss.", band: "", source: "Metal Odyssey, BraveWords"},
    {year: 1997, type: "Born", text: "Suzuka Nakamoto, known as Su-metal, is born in Hiroshima, Japan. She is the lead singer of Babymetal.", band: "", source: "Wikipedia, Generasia"},
    {year: 2006, type: "Event", text: "Iron Maiden play The Point in Dublin on the \"A Matter of Life and Death\" tour, a leg where they played the new album in its entirety.", band: "iron-maiden", source: "Wikipedia, Metal Odyssey"},
    {year: 2013, type: "Event", text: "Within Temptation release \"Dangerous\", featuring former Killswitch Engage singer Howard Jones, with its video, ahead of the album \"Hydra\".", band: "", source: "Blabbermouth, Wikipedia"}
  ],
  "12-21": [
    {year: 1953, type: "Born", text: "Bobby Liebling is born in Brooklyn, New York. He founded Pentagram and is the band's singer and only constant member.", band: "", source: "I Love Heavy Metal Radio, Wikipedia"},
    {year: 1983, type: "Event", text: "Van Halen release \"Jump\", the lead single from \"1984\". It becomes the band's only No. 1 hit on the Billboard Hot 100.", band: "", source: "I Love Heavy Metal Radio, iHeart, Wikipedia"},
    {year: 1994, type: "Album", text: "Japan's Loudness release their eleventh studio album, \"Heavy Metal Hippies\".", band: "", source: "I Love Heavy Metal Radio, Wikipedia"},
    {year: 2012, type: "Album", text: "Phoenix thrashers Flotsam and Jetsam release their eleventh studio album, \"Ugly Noise\".", band: "flotsam-and-jetsam", source: "I Love Heavy Metal Radio, Wikipedia"}
  ],
  "12-22": [
    {year: 1962, type: "Born", text: "Bruce Corbitt is born in Dallas, Texas. He fronted the Texas thrash bands Rigor Mortis and Warbeast, and died in 2019.", band: "", source: "I Love Heavy Metal Radio, Wikipedia"},
    {year: 1964, type: "Born", text: "Peter \"Peavy\" Wagner is born in Herne, Germany. He founded Rage in 1984 and is the band's bassist and singer.", band: "", source: "I Love Heavy Metal Radio, Wikipedia"},
    {year: 1966, type: "Born", text: "Marcel \"Schmier\" Schirmer is born in Freiburg im Breisgau, Germany. He is a founding member of Destruction and its singer and bassist.", band: "", source: "Wikipedia, Famous Birthdays"},
    {year: 1984, type: "Event", text: "Autograph release \"Turn Up the Radio\", the lead single from their debut album \"Sign In Please\". It climbs to No. 29 on the Billboard Hot 100.", band: "", source: "I Love Heavy Metal Radio, Wikipedia"}
  ],
  "12-23": [
    {year: 1956, type: "Born", text: "Dave Murray is born in Edmonton, London. Iron Maiden's guitarist since 1978, he and Steve Harris are the only two members on every one of the band's studio albums.", band: "iron-maiden", source: "I Love Heavy Metal Radio, Wikipedia"},
    {year: 1977, type: "Born", text: "Jari Mäenpää is born in Helsinki, Finland. He sang and played guitar in Ensiferum from 1996 to 2004, then poured everything into his own band, Wintersun.", band: "", source: "I Love Heavy Metal Radio, Wikipedia"},
    {year: 1987, type: "Event", text: "Mötley Crüe bassist Nikki Sixx overdoses on heroin and is declared dead before being revived. The night later shaped his book \"The Heroin Diaries\" and his band Sixx:A.M.", band: "", source: "I Love Heavy Metal Radio, Loudwire"},
    {year: 2012, type: "Remembering", text: "Mike Scaccia, guitarist of Rigor Mortis and Ministry, is pronounced dead just after midnight at 47, after collapsing onstage at The Rail Club in Fort Worth, Texas, during Bruce Corbitt's 50th birthday show.", band: "", source: "I Love Heavy Metal Radio, Wikipedia"}
  ],
  "12-24": [
    {year: 1945, type: "Born", text: "Ian Fraser \"Lemmy\" Kilmister is born in Stoke-on-Trent, England, on Christmas Eve. He grew up partly in North Wales, then founded Motörhead and led it on bass and vocals until his death in 2015.", band: "", source: "I Love Heavy Metal Radio, Dictionary of Welsh Biography"},
    {year: 1973, type: "Born", text: "Grutle Kjellson is born in Sveio, Norway. He co-founded Enslaved with guitarist Ivar Bjørnson in 1991 and has sung and played bass on every album since.", band: "", source: "I Love Heavy Metal Radio, Wikipedia"},
    {year: 1990, type: "Event", text: "Iron Maiden release \"Bring Your Daughter... to the Slaughter\" as a single in the UK. Despite a BBC Radio 1 ban, it enters the UK chart at No. 1 six days later, the band's only UK chart-topper.", band: "iron-maiden", source: "I Love Heavy Metal Radio, Wikipedia"},
    {year: 2000, type: "Album", text: "Within Temptation release their second album, \"Mother Earth\", in the Netherlands. The rest of Europe got it in August 2001, and it became the Dutch band's breakthrough.", band: "", source: "I Love Heavy Metal Radio, Wikipedia"}
  ],
  "12-25": [
    {year: 1975, type: "Formed", text: "Iron Maiden are formed on Christmas Day by bassist Steve Harris in Leyton, East London. He took the name from a film version of \"The Man in the Iron Mask\".", band: "iron-maiden", source: "This Day In Metal, I Love Heavy Metal Radio"},
    {year: 1976, type: "Born", text: "Tuomas Holopainen is born in Kitee, Finland. He founded Nightwish in 1996 and has been its keyboardist and main songwriter ever since.", band: "", source: "I Love Heavy Metal Radio, Wikipedia"},
    {year: 1989, type: "Album", text: "Pestilence release their second album, \"Consuming Impulse\", through Roadrunner Records. The Dutch band recorded it at Music Lab in Berlin with producer Harris Johns, and Europe got it on January 9, 1990.", band: "pestilence", source: "I Love Heavy Metal Radio, Wikipedia"}
  ],
  "12-26": [
    {year: 1963, type: "Born", text: "Lars Ulrich is born in Gentofte, Denmark. He went on to co-found Metallica and become one of the most famous drummers in metal.", band: "metallica", source: "American Songwriter, Wikipedia"},
    {year: 1968, type: "Event", text: "Led Zeppelin play their first show in North America, opening for Vanilla Fudge at the Auditorium Arena in Denver. It kicks off their first North American tour.", band: "", source: "Colorado Public Radio, Q105"},
    {year: 1981, type: "Event", text: "AC/DC's \"For Those About to Rock We Salute You\" hits No. 1 on the Billboard 200, the band's first US chart-topping album.", band: "", source: "Metal Odyssey, Q105"},
    {year: 1983, type: "Event", text: "KISS open the North American leg of their \"Lick It Up\" tour at the Omni in Atlanta.", band: "", source: "Metal Odyssey, Wikipedia"}
  ],
  "12-27": [
    {year: 1944, type: "Born", text: "Mick Jones is born in Portsmouth, England. The guitarist went on to found Foreigner in 1976.", band: "", source: "WRAT, Songfacts"},
    {year: 1969, type: "Event", text: "\"Led Zeppelin II\" begins its run at No. 1 on the Billboard 200. It went on to spend seven weeks there in all, ahead of The Beatles and The Rolling Stones that Christmas.", band: "", source: "WRAT, iHeartRadio"},
    {year: 1975, type: "Event", text: "Queen score their first No. 1 album in the UK with \"A Night at the Opera\".", band: "", source: "WRAT, iHeartRadio"},
    {year: 1985, type: "Event", text: "Metallica finish recording their third album, \"Master of Puppets\". It became one of the most important metal albums ever made.", band: "metallica", source: "WRAT, iHeartRadio"}
  ],
  "12-28": [
    {year: 1982, type: "Event", text: "Cliff Burton plays his first rehearsal with Metallica, at the El Cerrito house the band later called the MetalliMansion.", band: "metallica", source: "I Love Heavy Metal Radio, Ultimate Classic Rock"},
    {year: 1986, type: "Born", text: "Parker Lundgren is born in Port Townsend, Washington. He played guitar in Queensrÿche for more than a decade, until 2021.", band: "", source: "I Love Heavy Metal Radio, Wikipedia"},
    {year: 2009, type: "Remembering", text: "Remembering Jimmy \"The Rev\" Sullivan, founding drummer of Avenged Sevenfold, who died at his home in Huntington Beach, California, at 28.", band: "", source: "I Love Heavy Metal Radio, Blabbermouth"},
    {year: 2015, type: "Remembering", text: "Remembering Lemmy Kilmister, founder, singer and bassist of Motörhead, who died at home in Los Angeles days after turning 70.", band: "motörhead", source: "I Love Heavy Metal Radio, Kerrang!"}
  ],
  "12-29": [
    {year: 1947, type: "Born", text: "Cozy Powell is born in Cirencester, England. The hard-hitting drummer played with Rainbow, Whitesnake and Michael Schenker Group, and with Black Sabbath on \"Headless Cross\", \"Tyr\" and \"Forbidden\".", band: "black-sabbath", source: "I Love Heavy Metal Radio, Wikipedia"},
    {year: 1967, type: "Born", text: "Chris Barnes is born in Buffalo, New York. He was the first singer of Cannibal Corpse, from 1988 to 1995, and has fronted Six Feet Under ever since.", band: "", source: "I Love Heavy Metal Radio, Wikipedia"},
    {year: 2020, type: "Remembering", text: "Remembering Alexi Laiho, founding guitarist and singer of Children of Bodom, who died at his home in Helsinki, Finland, at 41.", band: "", source: "Blabbermouth, I Love Heavy Metal Radio"},
    {year: 2021, type: "Album", text: "Japan's Loudness release \"Sunburst\", their 28th studio album and first double album, made for the band's 40th anniversary on their own label. It reaches No. 5 on Japan's Oricon chart, their best showing since 1992.", band: "", source: "Wikipedia, JaME"}
  ],
  "12-30": [
    {year: 1956, type: "Born", text: "Joe Hasselvander is born. The drummer played on Pentagram's \"Be Forewarned\" and \"Sub-Basement\" and pounded the kit for Raven from 1987 to 2017.", band: "", source: "Wikipedia, I Love Heavy Metal Radio"},
    {year: 1978, type: "Event", text: "Iron Maiden start a two-day New Year's weekend session at Spaceward Studios in Cambridge, England, cutting the four-song demo that became \"The Soundhouse Tapes\": \"Prowler\", \"Invasion\", \"Iron Maiden\" and \"Strange World\".", band: "iron-maiden", source: "Wikipedia, Louder"},
    {year: 1979, type: "Born", text: "Tommy Clufetos is born in Detroit, Michigan. He drummed for Ted Nugent, Alice Cooper and Rob Zombie, joined Ozzy Osbourne's band in 2010 and toured with Black Sabbath on the \"13\" run and the farewell tour, \"The End\".", band: "black-sabbath", source: "Wikipedia, BraveWords"},
    {year: 2023, type: "Event", text: "Arch Enemy and guitarist Jeff Loomis part ways after about nine years, on friendly terms. Joey Concepcion, who had filled in for Loomis at European festivals in 2018, takes his place.", band: "arch-enemy", source: "Wikipedia, Antimusic"}
  ],
  "12-31": [
    {year: 1963, type: "Born", text: "Scott Ian is born in Queens, New York. The rhythm guitar engine of Anthrax, he has driven the band's riffs from the early 1980s to today.", band: "anthrax", source: "Wikipedia, BraveWords"},
    {year: 1973, type: "Event", text: "AC/DC play their first ever show, on New Year's Eve at Chequers nightclub in Sydney, Australia, with Dave Evans on vocals.", band: "", source: "Louder, BraveWords"},
    {year: 1984, type: "Event", text: "Def Leppard drummer Rick Allen loses his left arm in a car crash near Sheffield, England. He was back on stage with the band in August 1986, including Monsters of Rock at Castle Donington.", band: "", source: "Wikipedia, Ultimate Classic Rock"},
    {year: 1999, type: "Event", text: "Metallica see in the year 2000 with a New Year's Eve show at the Pontiac Silverdome in Michigan, with Kid Rock and Ted Nugent also on the bill.", band: "metallica", source: "Wikipedia, Metro Times"}
  ],
  "01-01": [
    {year: 1958, type: "Born", text: "David Wayne is born in Renton, Washington. He sang on Metal Church's first two albums, \"Metal Church\" and \"The Dark\", came back for 1999's \"Masterpeace\", and also fronted Reverend.", band: "metal-church", source: "Wikipedia, I Love Heavy Metal Radio"},
    {year: 1980, type: "Born", text: "Richie Faulkner is born in London, England. He joined Judas Priest in April 2011, taking over from founding guitarist K. K. Downing.", band: "judas-priest", source: "Wikipedia, American Songwriter"},
    {year: 2019, type: "Remembering", text: "Shane Bisnett, bassist of Ice Nine Kills from 2009 to 2011, who played on \"Safe Is Just a Shadow\", dies at 31.", band: "", source: "Wikipedia, Loudwire"},
    {year: 2023, type: "Remembering", text: "Sebastian Marino dies at 57. The guitarist played on Overkill's \"The Killing Kind\", \"From The Underground And Below\" and \"Necroshine\", and on Anvil's \"Worth The Weight\".", band: "overkill", source: "Wikipedia, Blabbermouth"}
  ],
  "01-02": [
    {year: 1962, type: "Born", text: "Chris Boltendahl is born. He is the founding singer of German heavy metal band Grave Digger, and later formed Hellryder with past members of Grave Digger and other bands.", band: "", source: "This Day In Metal, I Love Heavy Metal Radio"},
    {year: 1983, type: "Album", text: "Belgian band Acid release their self-titled debut album, one of the first bands on mainland Europe to pick up the New Wave of British Heavy Metal sound.", band: "", source: "This Day In Metal, I Love Heavy Metal Radio"},
    {year: 1985, type: "Album", text: "New York's Thrasher release their first album, \"Burning At The Speed Of Light\".", band: "", source: "This Day In Metal, I Love Heavy Metal Radio"},
    {year: 1992, type: "Album", text: "Therion release their second album, \"Beyond Sanctorum\", recorded as a trio after their bassist left before the sessions.", band: "", source: "This Day In Metal, I Love Heavy Metal Radio"}
  ],
  "01-03": [
    {year: 1954, type: "Born", text: "Ross \"The Boss\" Friedman is born in the Bronx, New York. He co-founded The Dictators in 1973 and Manowar in 1980, and played on Manowar's classic early albums. He died in March 2026 at 72.", band: "", source: "Wikipedia, Metal Shop Radio"},
    {year: 1959, type: "Born", text: "Tracy G (Tracy Grijalva) is born in Whittier, California. He played guitar for Dio on \"Strange Highways\" (1993), \"Angry Machines\" (1996) and the live album \"Inferno: Last in Live\".", band: "dio", source: "Wikipedia, Metal Shop Radio"},
    {year: 1985, type: "Event", text: "Iron Maiden pick up their \"World Slavery Tour\" again after the holiday break at Cincinnati Gardens in Ohio, with Twisted Sister opening.", band: "iron-maiden", source: "Wikipedia, Metal Shop Radio"},
    {year: 1986, type: "Event", text: "W.A.S.P. open for KISS at Freedom Hall Civic Center in Johnson City, Tennessee, on KISS's \"Asylum\" tour.", band: "", source: "Wikipedia, Metal Shop Radio"}
  ]
};
