# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026  Sona Kids Education contributors
"""Everything the app teaches, and the questions made from it."""

import os
import random

from .model import Book, Card, Category, Game, Question

ROUNDS = 8
LITTLE_ROUNDS = 5


def ask(text, right, wrong, praise="", choices=3):
    """A question with its choices in random order."""
    choices = [right] + random.sample(
        [w for w in dict.fromkeys(wrong) if w != right], choices - 1)
    random.shuffle(choices)
    return Question(text, choices, choices.index(right), praise)


def some(items, count=ROUNDS):
    items = list(items)
    return random.sample(items, min(count, len(items)))


# -- Letters -----------------------------------------------------------------
# letter: (two words that start with it, braille dots)
LETTERS = {
    "A": ("apple", "ant", "1"), "B": ("ball", "bear", "1 2"),
    "C": ("cat", "cup", "1 4"), "D": ("dog", "drum", "1 4 5"),
    "E": ("egg", "elephant", "1 5"), "F": ("fish", "foot", "1 2 4"),
    "G": ("goat", "gate", "1 2 4 5"), "H": ("hat", "hand", "1 2 5"),
    "I": ("ice", "igloo", "2 4"), "J": ("jam", "jump", "2 4 5"),
    "K": ("kite", "king", "1 3"), "L": ("lion", "leaf", "1 2 3"),
    "M": ("moon", "milk", "1 3 4"), "N": ("nose", "nest", "1 3 4 5"),
    "O": ("orange", "owl", "1 3 5"), "P": ("pig", "pan", "1 2 3 4"),
    "Q": ("queen", "quilt", "1 2 3 4 5"), "R": ("rabbit", "rain", "1 2 3 5"),
    "S": ("sun", "soap", "2 3 4"), "T": ("turtle", "toe", "2 3 4 5"),
    "U": ("umbrella", "up", "1 3 6"), "V": ("van", "violin", "1 2 3 6"),
    "W": ("water", "wagon", "2 4 5 6"), "X": ("x-ray", "", "1 3 4 6"),
    "Y": ("yo-yo", "yarn", "1 3 4 5 6"), "Z": ("zebra", "zipper", "1 3 5 6"),
}
ABC = list(LETTERS)


def dots(letter):
    nums = LETTERS[letter][2].split()
    return "dot 1" if nums == ["1"] else "dots " + " ".join(nums)


def letter_card(x):
    one, two, _d = LETTERS[x]
    words = "%s and %s" % (one, two) if two else one
    return Card("The letter %s" % x, "%s is for %s. In braille, %s is %s."
                % (x, words, x, dots(x)), ("letter", x), "the letter " + x)


def letter_quiz():
    out = []
    for i, x in enumerate(some([x for x in ABC if x != "X"])):
        word = random.choice(LETTERS[x][:2])
        others = [w for y in ABC if y not in (x, "X")
                  for w in LETTERS[y][:2]]
        praise = "%s starts with %s." % (word.capitalize(), x)
        if i % 2:
            out.append(ask("Which word starts with the letter %s?" % x,
                           word, others, praise))
        else:
            out.append(ask("What letter does the word %s start with?" % word,
                           x, ABC, praise))
    return out


def abc_quiz():
    return [ask("What letter comes after %s?" % ABC[i], ABC[i + 1], ABC,
                "%s, then %s." % (ABC[i], ABC[i + 1]))
            for i in some(range(25))]


def braille_quiz():
    return [ask("Which letter is %s in braille?" % dots(x), x, ABC,
                "%s is %s." % (x, dots(x))) for x in some(ABC[:10])]


# -- Numbers -----------------------------------------------------------------
WORDS = ("zero one two three four five six seven eight nine ten eleven twelve "
         "thirteen fourteen fifteen sixteen seventeen eighteen nineteen "
         "twenty").split()
NUMBER_FACTS = {
    0: "Zero means none at all.", 1: "You have one nose.",
    2: "You have two knees.", 3: "A tricycle has three wheels.",
    4: "A dog has four legs.", 5: "One hand has five fingers.",
    6: "A braille cell has six dots.", 7: "A week has seven days.",
    8: "A spider has eight legs.", 9: "A baseball team has nine players.",
    10: "Two hands have ten fingers.", 11: "Eleven is ten and one more.",
    12: "A dozen eggs is twelve eggs.",
}


def number_card(n):
    fact = NUMBER_FACTS.get(n, "%s is ten and %s more." % (
        WORDS[n].capitalize(), WORDS[n - 10] if n > 10 else ""))
    return Card("The number %d" % n, "%d. %s. %s" % (
        n, WORDS[n].capitalize(), fact), ("number", n))


def number_quiz():
    out = []
    for i, n in enumerate(some(range(1, 19))):
        near = [str(x) for x in range(21) if x != n]
        if i % 3 == 0:
            out.append(ask("What number comes after %d?" % n, str(n + 1),
                           near, "%d, then %d." % (n, n + 1)))
        elif i % 3 == 1:
            out.append(ask("What number comes before %d?" % n, str(n - 1),
                           near, "%d, then %d." % (n - 1, n)))
        else:
            group = random.sample(range(21), 3)
            out.append(ask("Which number is the biggest?", str(max(group)),
                           [str(g) for g in group],
                           "%d is the biggest." % max(group)))
    return out


def adding_quiz():
    pairs = some([(a, b) for a in range(1, 6) for b in range(1, 6)])
    return [ask("What is %d and %d more?" % (a, b), str(a + b),
                [str(x) for x in range(1, 11)],
                "%d and %d make %d." % (a, b, a + b)) for a, b in pairs]


# -- Shapes ------------------------------------------------------------------
# name: (what it is like, how to feel one, riddle, things with that shape)
SHAPES = {
    "circle": ("A circle is round, with no corners.",
               "Run your finger around the rim of a cup.",
               "I am round, with no corners. What am I?",
               ["a coin", "the rim of a cup"]),
    "square": ("A square has four corners and four sides. All its sides are "
               "the same.", "Feel a square cracker or a sticky note.",
               "I have four corners, and my four sides are all the same. "
               "What am I?", ["a square cracker", "a sticky note"]),
    "triangle": ("A triangle has three sides and three corners.",
                 "Feel a tortilla chip or a slice of pizza.",
                 "I have three sides and three corners. What am I?",
                 ["a slice of pizza", "a tortilla chip"]),
    "rectangle": ("A rectangle has four corners. It has two long sides and "
                  "two short sides.", "Feel a door or a book.",
                  "I have two long sides, two short sides, and four square "
                  "corners. What am I?", ["a door", "a dollar bill"]),
    "oval": ("An oval is like a circle that was stretched.",
             "Feel around the long way of an egg.",
             "I am like a stretched circle. What am I?",
             ["the outline of an egg"]),
    "star": ("This star has five points that stick out.",
             "Feel a star sticker or a star cookie cutter.",
             "I have five points that stick out. What am I?",
             ["a starfish"]),
    "heart": ("A heart has two bumps on top and one point at the bottom.",
              "Feel a heart cookie cutter.",
              "I have two bumps on top and a point at the bottom. What am I?",
              ["a valentine"]),
    "diamond": ("This diamond has four sides and stands on its point.",
                "Turn a square cracker so a corner points up.",
                "I have four sides and stand on my point. What am I?",
                ["a kite"]),
    "pentagon": ("A pentagon has five sides and five corners.",
                 "The front of a simple house, with its roof, is a pentagon.",
                 "I have five sides. What am I?",
                 ["the front of a toy house with a pointed roof"]),
    "hexagon": ("A hexagon has six sides and six corners.",
                "Feel the end of a pencil that has flat sides.",
                "I have six sides. What am I?",
                ["a honeycomb hole in a beehive"]),
    "octagon": ("An octagon has eight sides and eight corners.",
                "A stop sign is an octagon.",
                "I have eight sides. What am I?", ["a stop sign"]),
    "crescent": ("A crescent is a curved shape with two points, like a thin "
                 "moon.", "Feel a banana. It curves like a crescent.",
                 "I curve like a thin moon. What am I?", ["a thin moon"]),
}


def a(word):
    return ("an " if word[0] in "aeiou" else "a ") + word


def shape_card(name):
    like, feel = SHAPES[name][:2]
    return Card(name.capitalize(), "%s %s" % (like, feel), ("shape", name))


def shape_riddles():
    return [ask(SHAPES[s][2], s, list(SHAPES), SHAPES[s][0])
            for s in some(SHAPES)]


def shape_things():
    return [ask("What shape is %s?" % random.choice(SHAPES[s][3]), s,
                # A square is a kind of rectangle, and so on: not together.
                [x for x in SHAPES if not {s, x} in (
                    {"square", "rectangle"}, {"square", "diamond"},
                    {"circle", "oval"}, {"rectangle", "diamond"})],
                "It is %s." % a(s)) for s in some(SHAPES)]


# -- Colors ------------------------------------------------------------------
# name: (color to show, things, extra words)
COLORS = {
    "red": ("#d50000", ["a ripe strawberry", "a fire truck"],
            "Red feels warm and loud."),
    "yellow": ("#ffd600", ["a ripe banana", "a lemon"],
               "Yellow feels like warm sunshine."),
    "blue": ("#1565c0", ["a clear daytime sky", "a blueberry"],
             "Blue feels cool, like water."),
    "green": ("#2e7d32", ["fresh grass", "a frog"],
              "Green smells like cut grass."),
    "orange": ("#f57c00", ["a carrot", "a pumpkin"],
               "Red and yellow mixed make orange."),
    "purple": ("#6a1b9a", ["an eggplant", "grape jelly"],
               "Red and blue mixed make purple."),
    "pink": ("#f06292", ["bubble gum", "a flamingo"],
             "Red and white mixed make pink."),
    "brown": ("#5d4037", ["a chocolate bar", "a tree trunk"],
              "Brown is like the soil in a garden."),
    "black": ("#000000", ["the sky at midnight", "a lump of coal"],
              "Black is the darkest color."),
    "white": ("#ffffff", ["snow", "milk"],
              "White is the lightest color."),
    "gray": ("#757575", ["an elephant", "a rain cloud"],
             "Black and white mixed make gray."),
}
MIXES = [("red", "yellow", "orange"), ("red", "blue", "purple"),
         ("blue", "yellow", "green"), ("red", "white", "pink"),
         ("black", "white", "gray")]


def color_card(name):
    value, things, words = COLORS[name]
    return Card(name.capitalize(), "%s is the color of %s and %s. %s" % (
        name.capitalize(), things[0], things[1], words), ("color", value), "the color " + name)


def color_quiz():
    return [ask("What color is %s?" % random.choice(COLORS[c][1]), c,
                list(COLORS), "That is %s." % c) for c in some(COLORS)]


def mixing_quiz():
    return [ask("If you mix %s and %s, what color do you get?" % (x, y), z,
                [c for c in COLORS if c not in (x, y)],
                "%s and %s make %s." % (x.capitalize(), y, z))
            for x, y, z in some(MIXES)]


# -- Days, and months -------------------------------------------------------
DAYS = "Sunday Monday Tuesday Wednesday Thursday Friday Saturday".split()
MONTHS = ("January February March April May June July August September "
          "October November December").split()
ORDER = ("first second third fourth fifth sixth seventh eighth ninth tenth "
         "eleventh twelfth").split()


def order_quiz(names, kind):
    def make():
        out = []
        for i in some(range(len(names))):
            after = names[(i + 1) % len(names)]
            out.append(ask("What %s comes after %s?" % (kind, names[i]),
                           after, [x for x in names if x != names[i]],
                           "%s, then %s." % (names[i], after)))
        return out
    return make


def order_cards(names, kind):
    cards = []
    for i, name in enumerate(names):
        text = "%s is the %s %s." % (name, ORDER[i], kind)
        text += " Next comes %s." % names[(i + 1) % len(names)]
        cards.append(Card(name, text, ("text", name), name))
    return cards


# -- Sound it out --------------------------------------------------------------
# How to say each sound, spelled so that computer voices say it well. Voices
# cannot say a short vowel alone, so those point to a word instead.
SOUNDS = {"a": "the first sound in apple", "e": "the first sound in egg",
          "i": "the first sound in igloo", "o": "the first sound in octopus",
          "u": "the first sound in up", "x": "the last sound in fox",
          "c": "kuh"}
SOUNDS.update({x: x + "uh" for x in "bdfghjklmnprstvwyz"})
# Words that rhyme, with a picture for those that have one.
FAMILIES = {
    "at": ["cat", "mat", "hat", "bat", "rat"],
    "an": ["man", "fan", "pan", "can", "van"],
    "ap": ["cap", "map", "nap"],
    "ed": ["bed", "red"],
    "en": ["hen", "pen", "ten"],
    "et": ["net", "jet", "wet", "pet"],
    "ig": ["pig", "big", "dig"],
    "in": ["pin", "fin", "win"],
    "ip": ["lip", "zip", "dip"],
    "og": ["dog", "log", "fog"],
    "ot": ["hot", "pot", "dot"],
    "ox": ["fox", "box"],
    "un": ["sun", "run", "fun"],
    "ug": ["bug", "hug", "mug", "rug"],
    "up": ["cup", "pup"],
}
WORD_LIST = [w for family in FAMILIES.values() for w in family]
WORD_PICTURES = {
    "cat": "\U0001F431", "hat": "\U0001F452", "bat": "\U0001F987",
    "rat": "\U0001F400", "man": "\U0001F468", "can": "\U0001F96B",
    "van": "\U0001F690", "cap": "\U0001F9E2", "map": "\U0001F5FA",
    "bed": "\U0001F6CF", "hen": "\U0001F414", "pen": "\U0001F58A",
    "jet": "✈", "pig": "\U0001F437", "dog": "\U0001F436",
    "pot": "\U0001F372", "fox": "\U0001F98A", "box": "\U0001F4E6",
    "sun": "☀", "run": "\U0001F3C3", "bug": "\U0001F41B",
    "hug": "\U0001F917", "cup": "\U0001F964", "pup": "\U0001F436",
}


def sounds(word):
    """The first sound, and the rest: kuh, at. Any voice can say these."""
    rest = word[1:].replace("ip", "ipp")  # or voices say the letters I P
    return "%s, %s" % (SOUNDS[word[0]], rest)


def spelled(word):
    return ", ".join(word.upper())


def family(word):
    return next(f for f in FAMILIES.values() if word in f)


def word_card(w):
    rhymes = [x for x in family(w) if x != w][:2]
    return Card(w.capitalize(), "Sound it out: %s. %s! %s spells %s. "
                "It rhymes with %s." % (
                    sounds(w), w.capitalize(), spelled(w), w,
                    " and ".join(rhymes)),
                ("word", (w, WORD_PICTURES.get(w))), "the word " + w)


def blend_quiz(choices=3, rounds=ROUNDS):
    return [ask("Put the sounds together: %s. What word is it?" % sounds(w),
                w, [x for x in WORD_LIST if x not in family(w)],
                "%s spells %s." % (spelled(w), w), choices)
            for w in some(WORD_LIST, rounds)]


def rhyme_quiz(choices=3, rounds=ROUNDS):
    out = []
    for w in some(WORD_LIST, rounds):
        match = random.choice([x for x in family(w) if x != w])
        out.append(ask("What word rhymes with %s?" % w, match,
                       [x for x in WORD_LIST if x not in family(w)],
                       "%s and %s rhyme." % (w.capitalize(), match), choices))
    return out


def missing_quiz():
    """Only offers letters that do not make some other word."""
    out = []
    for w in some(WORD_LIST):
        n = 0 if w[0] == "f" else random.randrange(2)
        parts = list(w.upper())
        right, parts[n] = parts[n], "blank"
        pool = "AEIOU" if n == 1 else "BDGHLMNPRSTVWZ"
        wrong = [x for x in pool
                 if w[:n] + x.lower() + w[n + 1:] not in REAL_WORDS]
        if len(set(wrong) - {right}) < 2:
            wrong = [x for x in "QVJ" if x != right]
        out.append(ask("Spell %s: %s. What letter is missing?" % (
            w, ", ".join(parts)), right, wrong,
            "%s spells %s." % (spelled(w), w)))
    return out


REAL_WORDS = set(WORD_LIST) | set("""
    cot cut cit met mit mut hit hot hut het bet bit but bot rot rut ret rit
    men fin fen fun pun pin cane con van ven tan ran dan nan ban ham had has
    hag hap ham cad cab cam cop cup mop gap lap nap rap sap tap zap mad man
    mar mas nab nag nip bad bid bud bod bet beg ben led fed ted wed rod rid
    rad rub rut rum hen han hun hon pan pun pen den men ben ten tin tan ton
    nit not nut gnat bet get let met set vet jet jot jut wit web wed pat pit
    pot put peg pen pep per pug pog big bag beg bog bug fig gig jig rig wig
    dog dig dug did dim din dip bin din fin gin kin sin tin win fan fun fen
    won wan lap lop lit lid zap zit dip hip nip pip rip sip tip dab dog bog
    cog fog hog jog log don dot doe lag leg lug fig hat hit hut got hot
    lot not pot rot tot dot hop hog how pop pod bot box fax fix lox sox pox
    six sun son sin sub sum bun fun gun nun pun run ran rum rub rug dun
    tug bag beg big bog bud bum bun bus but bur dug hug jug lug mug pug rug
    hag hog hub hum hut mud mum mag rag rig cup cap cop cub cud cur cut pup
    pap pep pip pop pun pus put sup yup had hid lad lid led log sad red wad
    far fat fad fab pal pad par pas rap rat ram car cat cap can cab cad vat
    vas mat map mad wet pet per peg pew pea nap nab nan nag net new neb jaw
    ten tel tee ted tea bat bar bad bed bee bel bin bib bid bit bis dig dim
    pig pin pit pip fit fib fir fig win wig wit lip lit lib zip zig dot dog
    for fog fop fob box boy bob bow foe mam hum hub huh hue rue sue
    """.split())


# -- Animals -------------------------------------------------------------------
# name: (picture, sound, what its baby is called)
ANIMALS = {
    "cow": ("\U0001F42E", "moo", "calf"), "dog": ("\U0001F436", "woof",
                                                  "puppy"),
    "cat": ("\U0001F431", "meow", "kitten"),
    "pig": ("\U0001F437", "oink", "piglet"),
    "sheep": ("\U0001F411", "baa", "lamb"),
    "duck": ("\U0001F986", "quack", "duckling"),
    "horse": ("\U0001F434", "neigh", "foal"),
    "lion": ("\U0001F981", "roar", "cub"),
    "rooster": ("\U0001F413", "cock a doodle doo", None),
    "frog": ("\U0001F438", "ribbit", "tadpole"),
    "bee": ("\U0001F41D", "buzz", None),
    "snake": ("\U0001F40D", "hiss", None),
    "owl": ("\U0001F989", "hoo hoo", "owlet"),
    "mouse": ("\U0001F42D", "squeak", None),
    "goat": ("\U0001F410", "maa", "kid"),
}


def animal_card(name):
    picture, sound, baby = ANIMALS[name]
    text = "%s %s says %s." % ("An" if name[0] in "aeiou" else "A", name,
                               sound)
    if baby:
        text += " A baby %s is called %s." % (name, a(baby))
    return Card(name.capitalize(), text, ("emoji", picture))


def animal_sounds(choices=3, rounds=ROUNDS):
    # A sheep and a goat sound too much alike to be fair.
    return [ask("Who says %s?" % ANIMALS[x][1], x,
                [y for y in ANIMALS if {x, y} != {"sheep", "goat"}],
                "The %s says %s." % (x, ANIMALS[x][1]), choices)
            for x in some(ANIMALS, rounds)]


def animal_babies():
    babies = {x: v[2] for x, v in ANIMALS.items() if v[2]}
    return [ask("What is a baby %s called?" % x, b, list(babies.values()),
                "A baby %s is %s." % (x, a(b)))
            for x, b in some(babies.items())]


# -- My body -------------------------------------------------------------------
# name: (picture, words, question)
BODY = {
    "nose": ("\U0001F443", "Touch your nose. You smell with your nose.",
             "What do you smell with?"),
    "ears": ("\U0001F442", "Touch your ears. Ears are for hearing.",
             "What are for hearing?"),
    "eyes": ("\U0001F440", "Close your eyes and open them. Many people see "
             "with their eyes. Blind people learn with touch and sound.",
             "What can you close and open when you blink?"),
    "teeth": ("\U0001F9B7", "Tap your teeth together. Teeth chew your food.",
              "What do you chew with?"),
    "tongue": ("\U0001F445", "Stick out your tongue! You taste with it.",
               "What do you taste with?"),
    "hands": ("\U0001F44F", "Clap your hands. Hands hold and feel things.",
              "What do you clap with?"),
    "feet": ("\U0001F9B6", "Stamp your feet. Shoes go on your feet.",
             "What do you put shoes on?"),
    "legs": ("\U0001F9B5", "Pat your legs. Knees are in the middle of your "
             "legs.", "What has your knees in the middle?"),
    "arms": ("\U0001F4AA", "Wave your arms. You hug with your arms.",
             "What do you hug with?"),
    "head": ("\U0001F642", "Pat your head. A hat goes on your head.",
             "Where do you wear a hat?"),
    "tummy": ("\U0001F60B", "Rub your tummy. Your food goes to your tummy.",
              "Where does your food go when you eat it?"),
}


def body_card(name):
    picture, words, _q = BODY[name]
    return Card(name.capitalize(), words, ("emoji", picture), "the " + name)


def body_quiz(choices=3, rounds=ROUNDS):
    return [ask(BODY[x][2], x, list(BODY), "Your %s!" % x, choices)
            for x in some(BODY, rounds)]


# -- Weather and seasons -------------------------------------------------------
WEATHER = {
    "sunny": ("☀", "On a sunny day, you can feel the warm sun on your "
              "face.", "The sun is warm on your face. What is the weather?"),
    "rainy": ("\U0001F327", "On a rainy day, you can hear drops go pitter "
              "patter. Take an umbrella.",
              "Drops go pitter patter. What is the weather?"),
    "snowy": ("❄", "On a snowy day, cold, soft snow falls. Wear "
              "mittens.", "Cold, soft flakes fall down. What is the weather?"),
    "windy": ("\U0001F32C", "On a windy day, the air goes whoosh and pushes "
              "you.", "The air goes whoosh and pushes you. What is the "
              "weather?"),
    "stormy": ("⛈", "On a stormy day, thunder goes boom. Stay inside.",
               "Thunder goes boom. What is the weather?"),
}
SEASONS = {
    "spring": ("\U0001F337", "In spring, flowers grow and baby birds peep.",
               "Flowers start to grow and baby birds peep. What season is "
               "it?"),
    "summer": ("\U0001F349", "Summer is hot. It is a good time to swim.",
               "It is hot, and we go swimming. What season is it?"),
    "fall": ("\U0001F342", "In fall, dry leaves fall and go crunch.",
             "Dry leaves go crunch under your feet. What season is it?"),
    "winter": ("⛄", "Winter is cold. In some places it snows.",
               "It is cold, and we wear a warm coat. What season is it?"),
}


def weather_quiz(choices=3, rounds=ROUNDS):
    pool = [(x, t) for t in (WEATHER, SEASONS) for x in t]
    return [ask(t[x][2], x, list(t), "It is %s." % x, choices)
            for x, t in some(pool, rounds)]


def weather_cards():
    return [Card(x.capitalize(), t[x][1], ("emoji", t[x][0]), x)
            for t in (WEATHER, SEASONS) for x in t]


# -- Opposites -----------------------------------------------------------------
OPPOSITES = [("big", "small"), ("hot", "cold"), ("up", "down"),
             ("in", "out"), ("day", "night"), ("happy", "sad"),
             ("fast", "slow"), ("wet", "dry"), ("loud", "quiet"),
             ("soft", "hard"), ("full", "empty"), ("open", "closed")]


def opposite_quiz(choices=3, rounds=ROUNDS):
    words = [w for pair in OPPOSITES for w in pair]
    out = []
    for pair in some(OPPOSITES, rounds):
        x, y = random.sample(pair, 2)
        out.append(ask("What is the opposite of %s?" % x, y,
                       [w for w in words if w != x],
                       "%s and %s are opposites." % (x.capitalize(), y),
                       choices))
    return out


# -- Nursery rhymes and stories --------------------------------------------------
def lines_of(name):
    path = os.path.join(os.path.dirname(__file__), name)
    with open(path, encoding="utf-8") as fh:
        return [(x[:2], x[2:].strip(), x.strip()) for x in fh if x.strip()]


def load_rhymes():
    """Each rhyme: "# title | picture", its lines, and "? start | last word"."""
    books, endings = [], []
    for mark, rest, line in lines_of("rhymes.txt"):
        parts = [p.strip() for p in rest.split("|")]
        if mark == "# ":
            books.append(Book(parts[0], "Nursery rhyme"))
            books[-1].pages.append((parts[1], ""))
        elif mark == "? ":
            endings.append((parts[0], parts[1], books[-1].title))
        else:
            picture, words = books[-1].pages[0]
            books[-1].pages[0] = (picture, (words + "\n" + line).strip())
    for book in books:
        book.parts = [[("n", book.pages[0][1])]]
    return books, endings


def load_stories(name, kind=""):
    """Each story: "# title", "&" and who says each quotation, in order (see
    ROLES in speech.py), pages that begin with a picture, and questions
    "? question | right | wrong | wrong"."""
    books = []
    for mark, rest, line in lines_of(name):
        if mark == "# ":
            books.append(Book(rest, kind))
            books[-1].asks = []
        elif mark == "& ":
            books[-1].cast = rest.split()
        elif mark == "? ":
            books[-1].asks.append([p.strip() for p in rest.split("|")])
        else:
            books[-1].pages.append(tuple(line.split(" ", 1)))
    for book in books:
        cast = iter(book.cast)
        for _picture, words in book.pages:
            # Splitting at quotation marks, every second piece is spoken.
            book.parts.append([
                (next(cast) if i % 2 else "n", piece.strip())
                for i, piece in enumerate(words.split('"')) if piece.strip()])
        if next(cast, None):
            raise ValueError("too many speakers: " + book.title)
        title = "Questions: " + book.title
        book.game = Game(title, title, "Questions about the story", "quiz",
                         lambda asks=book.asks: [
                             ask(q, right, wrong, "Yes, %s." % right)
                             for q, right, *wrong in asks], book=True)
    return books


RHYMES, ENDINGS = load_rhymes()
STORIES = (load_stories("stories.txt")
           + load_stories("fairytales.txt", "Fairy tale"))


def rhyme_endings(choices=3, rounds=ROUNDS):
    words = [e[1] for e in ENDINGS]
    return [ask("Finish the rhyme. %s..." % start, last, words,
                "%s %s." % (start, last), choices)
            for start, last, _title in some(ENDINGS, rounds)]


# -- Little games, for ages two to five ----------------------------------------
def little_letters():
    out = []
    for x in some([x for x in ABC if x != "X"], LITTLE_ROUNDS):
        word = LETTERS[x][0]
        out.append(ask("What starts with %s?" % x, word,
                       [LETTERS[y][0] for y in ABC if y not in (x, "X")],
                       "%s starts with %s." % (word.capitalize(), x), 2))
    return out


def little_numbers():
    return [ask("Listen and count. %s. How many claps?" % ", ".join(
        ["clap"] * n), str(n), [str(x) for x in range(1, 6)],
        "%d clap%s." % (n, "" if n == 1 else "s"), 2)
        for n in some(range(1, 6), LITTLE_ROUNDS)]


def little_shapes():
    ideas = [("Which one is round like a ball?", "circle"),
             ("Which one has three corners, like pizza?", "triangle"),
             ("Which one has pointy points, like a starfish?", "star"),
             ("Which one means love?", "heart"),
             ("Which one is like a square cracker?", "square")]
    return [ask(q, right, [s for _q, s in ideas], "It is a %s." % right, 2)
            for q, right in some(ideas, LITTLE_ROUNDS)]


def little_colors():
    ideas = [("a banana", "yellow"), ("grass", "green"), ("snow", "white"),
             ("a strawberry", "red"), ("a carrot", "orange"),
             ("a clear daytime sky", "blue")]
    return [ask("What color is %s?" % thing, c, [x for _t, x in ideas],
                "That is %s." % c, 2) for thing, c in some(ideas,
                                                           LITTLE_ROUNDS)]


def little_names(names, kind):
    silly = ["banana", "puppy", "sock", "teddy bear", "spoon", "shoe"]
    return lambda: [ask("Which one is a %s?" % kind, x, silly,
                        "%s is a %s." % (x, kind), 2)
                    for x in some(names, LITTLE_ROUNDS)]


def find_rounds(cards):
    def make():
        titles = [c.title for c in cards]
        return [ask("Find %s." % c.find, c.title, titles,
                    "You found %s." % c.find, 2)
                for c in some(cards, LITTLE_ROUNDS)]
    return make


def little(cards, title, tip, make):
    """The three little games that every section has."""
    return [
        Game("Press any key", "Press any key", "Every key you press tells "
             "you something new", "any", None, True),
        Game("Find it", "Find it", "Listen, and pick one of two pictures",
             "find", find_rounds(cards), True),
        Game(title, title, tip, "quiz", make, True)]


def pair(make):
    return lambda: make(2, LITTLE_ROUNDS)


def section(key, name, label, description, learn, cards, small, games,
            easy=None, books=()):
    return Category(key, name, label, description, learn, cards,
                    little(easy or cards, *small) + games, books)


LETTER_CARDS = [letter_card(x) for x in ABC]
NUMBER_CARDS = [number_card(n) for n in range(21)]
WORD_CARDS = [word_card(w) for w in WORD_LIST]
DAY_CARDS = order_cards(DAYS, "day of the week")
MONTH_CARDS = order_cards(MONTHS, "month of the year")

CATEGORIES = [
    section("letters", "Letters", "_Letters", "Learn A to Z, and braille",
            "Learn the letters", LETTER_CARDS,
            ("What starts with it", "Pick the word that starts with a "
             "letter", little_letters), [
        Game("Find the letter key", "_Find the letter key",
             "Hear a letter, and press it on the keyboard", "keys",
             lambda: some(ABC)),
        Game("First letters", "F_irst letters",
             "What letter does a word start with?", "quiz", letter_quiz),
        Game("What comes next", "_What comes next",
             "Put the alphabet in order", "quiz", abc_quiz),
        Game("Braille letters", "B_raille letters",
             "Match braille dots with the letters A to J", "quiz",
             braille_quiz)]),
    section("words", "Sound It Out", "So_und It Out",
            "Sound out and spell words like cat, mat and dog",
            "Sound out words", WORD_CARDS,
            ("Put the sounds together", "Hear the sounds, and pick the word",
             pair(blend_quiz)), [
        Game("Spell the word", "_Spell the word",
             "Hear a word, and type its letters one by one", "spell",
             lambda: some(WORD_LIST)),
        Game("Guess the word", "_Guess the word",
             "Put the sounds together to make a word", "quiz", blend_quiz),
        Game("Rhyming words", "_Rhyming words",
             "What word sounds like cat?", "quiz", rhyme_quiz),
        Game("Missing letters", "_Missing letters",
             "What letter is missing from the word?", "quiz",
             missing_quiz)]),
    section("numbers", "Numbers", "_Numbers", "Learn to count and add",
            "Learn the numbers", NUMBER_CARDS,
            ("How many claps", "Listen, and count the claps",
             little_numbers), [
        Game("Counting", "_Counting", "Press a button the right number of "
             "times", "count", lambda: some(range(1, 11))),
        Game("Find the number key", "_Find the number key",
             "Hear a number, and press it on the keyboard", "keys",
             lambda: some([str(n) for n in range(10)])),
        Game("Number quiz", "Number _quiz",
             "Before, after, and biggest", "quiz", number_quiz),
        Game("Adding", "_Adding", "Put two small numbers together", "quiz",
             adding_quiz)], NUMBER_CARDS[1:11]),
    section("shapes", "Shapes", "_Shapes", "Learn shapes you can see and "
            "feel", "Learn the shapes", [shape_card(s) for s in SHAPES],
            ("Easy shapes", "Pick the right shape", little_shapes), [
        Game("Shape riddles", "Shape _riddles",
             "Guess the shape from its sides and corners", "quiz",
             shape_riddles),
        Game("Shapes around us", "Shapes _around us",
             "What shape is it?", "quiz", shape_things)],
            [shape_card(s) for s in list(SHAPES)[:7]]),
    section("colors", "Colors", "_Colors", "Learn colors and what they "
            "make", "Learn the colors", [color_card(c) for c in COLORS],
            ("Easy colors", "Pick the right color", little_colors), [
        Game("What color is it", "_What color is it",
             "Match things and their colors", "quiz", color_quiz),
        Game("Mixing colors", "_Mixing colors",
             "What do two colors make?", "quiz", mixing_quiz)]),
    section("days", "Days of the Week", "_Days of the Week",
            "Learn Sunday to Saturday", "Learn the days", DAY_CARDS,
            ("Which one is a day", "Pick the day, not the silly word",
             little_names(DAYS, "day")), [
        Game("Days of the week", "_What day comes next",
             "Put the days in order", "quiz", order_quiz(DAYS, "day"))]),
    section("months", "Months of the Year", "_Months of the Year",
            "Learn January to December", "Learn the months", MONTH_CARDS,
            ("Which one is a month", "Pick the month, not the silly word",
             little_names(MONTHS, "month")), [
        Game("Months of the year", "_What month comes next",
             "Put the months in order", "quiz",
             order_quiz(MONTHS, "month"))]),
    section("animals", "Animals", "_Animals", "Learn animals and their "
            "sounds", "Learn the animals", [animal_card(x) for x in ANIMALS],
            ("Who says it", "Hear an animal sound, and pick the animal",
             pair(animal_sounds)), [
        Game("Animal sounds", "Animal _sounds", "Who makes that sound?",
             "quiz", animal_sounds),
        Game("Animal babies", "Animal _babies",
             "What is a baby animal called?", "quiz", animal_babies)]),
    section("body", "My Body", "My _Body", "Learn the parts of your body",
            "Learn about your body", [body_card(x) for x in BODY],
            ("Easy body parts", "Pick the right part of your body",
             pair(body_quiz)), [
        Game("Body riddles", "Body _riddles", "What part of you is it?",
             "quiz", body_quiz)]),
    section("weather", "Weather and Seasons", "_Weather and Seasons",
            "Learn about sun, rain, snow, and the four seasons",
            "Learn weather and seasons", weather_cards(),
            ("Easy weather", "Pick the right weather or season",
             pair(weather_quiz)), [
        Game("Weather riddles", "Weather _riddles",
             "What weather or season is it?", "quiz", weather_quiz)]),
    section("opposites", "Opposites", "O_pposites", "Learn words like big "
            "and small", "Learn opposites",
            [Card(x.capitalize(), "The opposite of %s is %s." % (x, y),
                  ("text", x), "the word " + x)
             for p in OPPOSITES for x, y in (p, p[::-1])],
            ("Easy opposites", "Pick the opposite", pair(opposite_quiz)), [
        Game("Opposite words", "Opposite _words", "What is the opposite?",
             "quiz", opposite_quiz)]),
    section("rhymes", "Nursery Rhymes", "Nurser_y Rhymes",
            "Mother Goose and other rhymes, like Twinkle, Twinkle, Little "
            "Star",
            "Hear the rhymes one by one",
            [Card(b.title, b.pages[0][1], ("emoji", b.pages[0][0]), b.title)
             for b in RHYMES],
            ("Easy rhyme endings", "Pick the word that ends the rhyme",
             pair(rhyme_endings)), [
        Game("Finish the rhyme", "_Finish the rhyme",
             "What word comes last?", "quiz", rhyme_endings)],
            books=RHYMES),
    Category("stories", "Story Time", "Story T_ime",
             "Choose a story book, a fairy tale or a nursery rhyme, and it "
             "will be read to you", "", [],
             [b.game for b in STORIES], STORIES + RHYMES),
]
