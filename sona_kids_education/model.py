# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026  Sona Kids Education contributors
"""Plain data types."""


class Question:
    def __init__(self, text, choices, answer, praise=""):
        self.text = text
        self.choices = list(choices)
        self.answer = answer  # index into choices
        self.praise = praise  # said after the right answer


class Card:
    """Something to learn: a name, words to hear, and a picture."""

    def __init__(self, title, text, picture, find=None):
        self.title = title
        self.find = find or "the " + title.lower()  # "Find the circle."
        self.text = text
        self.picture = picture  # (kind, value), drawn by picture.py


class Game:
    """kind is the name of a game in play.GAMES. Little games are for ages
    two to five."""

    def __init__(self, title, label, tip, kind, make, little=False,
                 book=False):
        self.title = title
        self.label = label
        self.tip = tip
        self.kind = kind
        self.little = little
        self.book = book  # questions about a book, opened from the book
        self.make = make  # returns a fresh list of things to ask


class Book:
    """Something to be read aloud: a story, or a rhyme with one page."""

    def __init__(self, title, kind=""):
        self.title = title
        self.kind = kind  # such as "Fairy tale", or nothing for other stories
        self.pages = []  # (picture, words)
        self.parts = []  # for each page, a list of (who, words): see content
        self.game = None  # questions about it

    def words(self):
        return "%s.\n%s" % (self.title, "\n".join(p[1] for p in self.pages))


class Category:
    def __init__(self, key, name, label, description, learn, cards, games,
                 books=()):
        self.key = key
        self.name = name
        self.label = label
        self.description = description
        self.learn = learn
        self.cards = cards
        self.games = games
        self.books = list(books)
