# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026  Sona Kids Education contributors
"""One part of the app, such as Letters: cards to learn, and games."""

from ..common import Section
from ..play import GAMES, CardsView, star_words, stars


class CategorySection(Section):
    def __init__(self, ctx, category):
        self.category = category
        self.key = category.key
        self.title = category.name
        self.intro = category.description + "."
        self._last = 0
        super().__init__(ctx)

    def status(self, game):
        name = "%s: %s" % (self.title, game.title)
        best = self.ctx.progress.quizzes.get(name)
        saved = self.ctx.progress.unfinished.get(name)
        words = ["game"]
        if saved:
            words.append("keep playing at question %d" % (saved["index"] + 1))
        if best:
            words.append(star_words(stars(best["score"], best["total"])))
        return ", ".join(words)

    def show_menu(self):
        items = [("L_earn: " + self.category.learn, self.open_cards,
                  "%d things to learn" % len(self.category.cards))]
        for n, game in enumerate(self.category.games, 1):
            label = ("Ages 2 to 5: " if game.little else "") + game.label
            items.append(("%s, %s" % (label, self.status(game)),
                          lambda g=game, n=n: self.open_game(g, n), game.tip))
        self.set_menu(self.intro, items)
        # Come back to the button used last.
        self._first = self.menu_box.get_children()[1 + self._last]
        super().show_menu()

    def on_show(self):
        self._last = 0
        super().on_show()

    def open_cards(self):
        self._last = 0
        self.open_activity(CardsView(self))

    def open_game(self, game, position=None):
        if position is not None:
            self._last = position
        self.open_activity(GAMES[game.kind](self, game))
