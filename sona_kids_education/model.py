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

    def __init__(self, title, text, picture):
        self.title = title
        self.text = text
        self.picture = picture  # (kind, value), drawn by picture.py


class Game:
    """kind is "quiz" (questions), "keys" (find the key) or "count"."""

    def __init__(self, title, label, tip, kind, make):
        self.title = title
        self.label = label
        self.tip = tip
        self.kind = kind
        self.make = make  # returns a fresh list of things to ask


class Category:
    def __init__(self, key, name, label, description, learn, cards, games):
        self.key = key
        self.name = name
        self.label = label
        self.description = description
        self.learn = learn
        self.cards = cards
        self.games = games
