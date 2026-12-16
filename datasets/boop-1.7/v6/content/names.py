"""Names for Boop-1.7's dialogue data. Written for this dataset by Claude Code (Evren Phoenix's project, MIT).

Real given names from many cultures and spellings, names that are also ordinary English words
(Rose, Sunny, Clover, Pebble), names with accents, hyphens and apostrophes, and a deterministic
generator of invented names. Every name is assigned to train, dev or test by a hash of its text
(see split.py), so test names are never seen in training.
"""

import random

BRITISH_IRISH = """
Oliver George Harry Jack Jacob Noah Charlie Thomas Oscar William James Leo Alfie Henry Joshua Freddie
Archie Ethan Isaac Alexander Joseph Edward Samuel Max Daniel Arthur Lucas Mohammed Logan Theo Harrison
Benjamin Mason Sebastian Finley Adam Dylan Zachary Riley Teddy Toby Lewis Jenson Elliot Rory Callum
Olivia Amelia Isla Ava Emily Isabella Mia Poppy Ella Lily Evie Sophia Sophie Grace Freya Charlotte
Florence Daisy Phoebe Alice Matilda Ruby Rosie Imogen Eleanor Harriet Millie Esme Martha Holly Bethany
Abigail Lucy Megan Chloe Hannah Jessica Lauren Rebecca Katie Amy Laura Gemma Kirsty Shona Fiona Morag
Ailsa Eilidh Iona Catriona Mhairi Kenzie Hamish Angus Euan Fraser Struan Lachlan Alasdair Ruaridh
Cerys Ffion Seren Nia Carys Bethan Rhian Sioned Gwen Megan Dafydd Rhys Gethin Iolo Osian Emrys Huw
Aled Tomos Owain Gruffydd Llewelyn Branwen Angharad Eluned Niamh Aoife Saoirse Ciara Siobhan Orla
Roisin Grainne Caoimhe Sinead Aisling Cian Oisin Darragh Padraig Eoin Ruairi Colm Fergal Declan Ronan
Tadhg Conor Seamus Brendan Kieran Fionn Sorcha Clodagh Maeve Brigid Nuala Deirdre Dervla Una
Nigel Trevor Colin Gareth Graham Malcolm Keith Derek Clive Barry Kevin Gary Wayne Darren Lee Craig
Sharon Tracey Karen Julie Joanne Nicola Michelle Kerry Leanne Stacey Gillian Pauline Maureen Brenda
Doreen Mavis Edna Gladys Ethel Winifred Dorothy Margaret Brian Geoffrey Bernard Reginald Cyril Stanley
""".split()

WORLD = """
Aarav Vihaan Arjun Rohan Priya Ananya Aditi Kavya Diya Ishaan Rahul Sanjay Deepa Meera Lakshmi Ravi
Sunita Anil Vikram Neha Pooja Amrit Harpreet Gurpreet Jaspreet Manpreet Simran Rajinder Balwinder
Fatima Aisha Zainab Maryam Khadija Yusuf Ibrahim Omar Ali Hassan Hussein Bilal Hamza Imran Ayesha
Zara Sana Amina Layla Noor Samira Tariq Karim Nadia Farah Rania Yasmin Leila Amir Reza Darius Shirin
Chidi Ngozi Chiamaka Emeka Obinna Adaeze Kemi Tunde Folake Bisi Femi Yemi Ade Funmilayo Oluwaseun
Kwame Kofi Ama Akua Yaw Abena Esi Kojo Nana Thandiwe Sipho Lerato Thabo Zanele Nomvula Mandla Wanjiru
Wei Mei Ling Hui Jun Xin Yan Hao Jing Li Chen Lan Hiroshi Yuki Haruto Sakura Aiko Kenji Yuna Ren Sora
Minjun Jiwoo Seoyeon Hana Jisoo Hyun Daeho Thanh Linh Minh Anh Quang Hoa Duc Mai Tuan Nguyet
Mateo Santiago Diego Camila Valentina Lucia Sofia Isabel Carmen Pablo Javier Alejandro Luis Elena
Marco Giulia Francesca Luca Matteo Chiara Giorgio Alessandro Federica Paolo Pietro Bianca Lorenzo
Hans Lukas Jonas Lena Anna Greta Klaus Jurgen Heidi Ingrid Astrid Lars Sven Erik Freja Nils Mikkel
Pierre Amelie Camille Louis Manon Juliette Etienne Margaux Antoine Celine Hugo Agathe Baptiste Ines
Piotr Kasia Agnieszka Tomasz Magda Marek Ewa Zofia Bartek Oskar Andrei Ivan Natasha Olga Dmitri Katya
Mihai Ioana Bogdan Elif Emre Mehmet Ayse Deniz Burak Selin Kerem Nikos Eleni Yannis Sofia Dimitri
Kai Tane Aroha Mere Wiremu Talia Malia Keanu Leilani Moana Koa Tama Aiyana Takoda Dakota Nayeli
""".split()

WORD_NAMES = """
Rose Hope Sunny Clover Ember Pebble River Sky Max Grace Joy May Summer Autumn Robin Jay Bill Mark Will
Pat Faith Dawn Holly Ivy Lily Daisy Poppy Hazel Willow Ash Rowan Heather Jasmine Violet Iris Pearl
Ruby Amber Jade Crystal Storm Rain Misty Bunny Honey Candy Coco Ginger Pepper Maple Olive Basil Sage
Bean Biscuit Button Pickle Bumble Sprout Pip Penny Rocky Sandy Rusty Dusty Buddy Ace King Duke Major
Story Echo Nova Luna Star Angel Blue Lake North Wren Lark Fern Moss Birch Cedar Reed Brook Bay Cliff
""".split()

UNUSUAL = """
Aberystwyth Xanthe Zebedee Peregrine Ottoline Ptolemy Quillon Thaddeus Euphemia Bartholomew Cosmo
Wilhelmina Fenella Tarquin Araminta Persephone Leocadia Ignatius Hyacinth Montgomery Barnaby Clementine
Zephyrine Evren Aurelius Octavia Maximilian Philippa Rosalind Theodora Wolfgang Cressida Jemima Inigo
Ludovica Florian Seraphina Gwendolyn Augustin Bramwell Cordelia Lysander Isadora Ezekiel Marigold
Zoë Chloë Siân Siôn Renée José Zoé André Inès Bríd Seán Máire Éabha Dónal Søren Björn Jürgen Ångström
Mary-Jane Jean-Luc Anne-Marie Lily-Rose Jean-Paul Mary-Kate Ana-Lucia Ella-Mae Billie-Jo
D'Arcy O'Neil Ka'iulani N'Golo
Xyla Kiyo Quorra Jaxon Brayden Kayleigh Mackenzie Nevaeh Rhiannon Jayden Aaliyah Khaleesi
""".split()

# Spelling variants of the same name: copying must keep the user's exact spelling.
VARIANTS = [
    ("Katherine", "Kathryn", "Catherine", "Katharine", "Kathrine"), ("Sean", "Shaun", "Shawn", "Seán"),
    ("Isobel", "Isabel", "Isabelle", "Izzy"), ("Ellie", "Elly", "Ellee"), ("Megan", "Meghan", "Meagan"),
    ("Steven", "Stephen", "Stevan"), ("Aiden", "Aidan", "Ayden", "Aden"), ("Sara", "Sarah", "Sahra"),
    ("Jon", "John", "Jhon"), ("Alisha", "Alicia", "Aleesha"), ("Phillip", "Philip", "Filip"),
    ("Leigh", "Lee", "Li"), ("Mohammed", "Muhammad", "Mohamed", "Mohammad"), ("Zachary", "Zakary", "Zak"),
    ("Kaitlyn", "Caitlin", "Katelyn", "Caitlyn"), ("Niamh", "Neve", "Neev"), ("Freya", "Freyja", "Freja"),
]

_ONSETS = ["b", "br", "d", "dr", "f", "fl", "g", "gr", "h", "j", "k", "kl", "l", "m", "n", "p", "pr",
           "r", "s", "sh", "st", "t", "th", "tr", "v", "w", "y", "z", "ch", "qu", "x", "bl", "sk", "sn"]
_VOWELS = ["a", "e", "i", "o", "u", "ai", "ee", "oo", "ia", "ou", "ae", "y", "ei", "io", "au"]
_CODAS = ["", "", "", "n", "r", "l", "s", "th", "x", "nd", "rk", "ll", "m", "sh", "z", "nn", "ck", "ph"]


def invented_names(count, seed):
    """Pronounceable invented names (1-4 syllables), deterministic for a seed."""
    rng = random.Random(seed)
    seen, out = set(), []
    while len(out) < count:
        syl = rng.choice([1, 2, 2, 2, 3, 3, 4])
        s = "".join(rng.choice(_ONSETS if i == 0 or rng.random() < 0.8 else [""]) + rng.choice(_VOWELS)
                    for i in range(syl)) + rng.choice(_CODAS)
        name = s[0].upper() + s[1:]
        if 3 <= len(name) <= 13 and name not in seen:
            seen.add(name)
            out.append(name)
    return out


def all_real_names():
    seen, out = set(), []
    for n in BRITISH_IRISH + WORLD + WORD_NAMES + UNUSUAL + [v for g in VARIANTS for v in g]:
        if n not in seen:
            seen.add(n)
            out.append(n)
    return out


# Boop's own name and the creator's name are never used as a user name except deliberately.
RESERVED = {"Boop", "Evren", "Phoenix"}
