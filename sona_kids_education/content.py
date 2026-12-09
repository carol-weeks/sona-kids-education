# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026  Sona Kids Education contributors
"""Everything the app teaches, and the questions made from it."""

import random

from .model import Card, Category, Game, Question

ROUNDS = 8


def ask(text, right, wrong, praise=""):
    """A question with three choices in random order."""
    choices = [right] + random.sample(
        [w for w in dict.fromkeys(wrong) if w != right], 2)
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
                % (x, words, x, dots(x)), ("letter", x))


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
        name.capitalize(), things[0], things[1], words), ("color", value))


def color_quiz():
    return [ask("What color is %s?" % random.choice(COLORS[c][1]), c,
                list(COLORS), "That is %s." % c) for c in some(COLORS)]


def mixing_quiz():
    return [ask("If you mix %s and %s, what color do you get?" % (x, y), z,
                [c for c in COLORS if c not in (x, y)],
                "%s and %s make %s." % (x.capitalize(), y, z))
            for x, y, z in some(MIXES)]


# -- Days and months ---------------------------------------------------------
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


def day_cards():
    cards = [Card(d, "%s is the %s day of the week." % (d, ORDER[i]),
                  ("text", d)) for i, d in enumerate(DAYS)]
    return cards + [Card(m, "%s is the %s month of the year." % (m, ORDER[i]),
                         ("text", m)) for i, m in enumerate(MONTHS)]


CATEGORIES = [
    Category("letters", "Letters", "_Letters", "Learn A to Z, and braille",
             "Learn the letters", [letter_card(x) for x in ABC], [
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
    Category("numbers", "Numbers", "_Numbers", "Learn to count and add",
             "Learn the numbers", [number_card(n) for n in range(21)], [
        Game("Counting", "_Counting", "Press a button the right number of "
             "times", "count", lambda: some(range(1, 11))),
        Game("Find the number key", "_Find the number key",
             "Hear a number, and press it on the keyboard", "keys",
             lambda: some([str(n) for n in range(10)])),
        Game("Number quiz", "Number _quiz",
             "Before, after, and biggest", "quiz", number_quiz),
        Game("Adding", "_Adding", "Put two small numbers together", "quiz",
             adding_quiz)]),
    Category("shapes", "Shapes", "_Shapes", "Learn shapes you can see and "
             "feel", "Learn the shapes", [shape_card(s) for s in SHAPES], [
        Game("Shape riddles", "Shape _riddles",
             "Guess the shape from its sides and corners", "quiz",
             shape_riddles),
        Game("Shapes around us", "Shapes _around us",
             "What shape is it?", "quiz", shape_things)]),
    Category("colors", "Colors", "_Colors", "Learn colors and what they "
             "make", "Learn the colors", [color_card(c) for c in COLORS], [
        Game("What color is it", "_What color is it",
             "Match things and their colors", "quiz", color_quiz),
        Game("Mixing colors", "_Mixing colors",
             "What do two colors make?", "quiz", mixing_quiz)]),
    Category("days", "Days and Months", "_Days and Months",
             "Learn the days of the week and the months of the year",
             "Learn the days and months", day_cards(), [
        Game("Days of the week", "_Days of the week",
             "What day comes next?", "quiz", order_quiz(DAYS, "day")),
        Game("Months of the year", "_Months of the year",
             "What month comes next?", "quiz", order_quiz(MONTHS, "month"))]),
]
