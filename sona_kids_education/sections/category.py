# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026  Sona Kids Education contributors
"""One part of the app, such as Letters: cards to learn, and games."""

from ..common import Section
from ..play import GAMES, BookView, CardsView, star_words, stars
from ..recording import READERS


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
        self.choosing = False
        items = []
        if self.category.books and not self.category.cards:  # Story Time
            items.append(("_Who reads to me: %s" % dict(READERS)[
                self.ctx.settings.get("reader")], self.choose_reader,
                "Choose an A.I. voice, the computer's voices, or your screen "
                "reader"))
        if self.category.cards:
            items.append(("L_earn: " + self.category.learn, self.open_cards,
                          "%d things to learn" % len(self.category.cards)))
        games = [g for g in self.category.games if not g.book]
        for n, game in enumerate(games, 1):
            label = ("Ages 2 to 5: " if game.little else "") + game.label
            items.append(("%s, %s" % (label, self.status(game)),
                          lambda g=game, n=n: self.open_game(g, n), game.tip))
        for book in self.category.books:
            items.append((self.book_label(book),
                          lambda b=book, at=len(items): self.open_book(b, at),
                          "Read aloud"))
        self.set_menu(self.intro, items)
        # Come back to the button used last.
        self._first = self.menu_box.get_children()[1 + self._last]
        super().show_menu()

    def choose_reader(self):
        now = self.ctx.settings.get("reader")

        def pick(key, words):
            self.ctx.settings.set("reader", key)
            self._last = 0
            self.show_menu()
            self.ctx.tell("%s will read to you." % words)
        self.set_menu("Who should read to you?", [
            (words + (", chosen now" if key == now else ""),
             lambda k=key, w=words: pick(k, w), None)
            for key, words in READERS])
        self.choosing = True
        self._first = self.menu_box.get_children()[
            1 + [k for k, _w in READERS].index(now)]
        super().show_menu()

    def back(self):
        if getattr(self, "choosing", False) and \
                self.stack.get_visible_child_name() == "menu":
            self.show_menu()
        else:
            super().back()

    def on_show(self):
        self._last = 0
        super().on_show()

    def book_label(self, book):
        words = [book.title]
        if book.kind and not self.category.cards:
            words = ["%s: %s" % (book.kind, book.title)]
        page = self.ctx.progress.bookmarks.get(
            "%s: %s" % (self.title, book.title), 0)
        if page and page < len(book.pages) - 1:
            words.append("continue at page %d" % (page + 1))
        best = book.game and self.ctx.progress.quizzes.get(
            "%s: %s" % (self.title, book.game.title))
        if best:
            words.append(star_words(stars(best["score"], best["total"])))
        return ", ".join(words)

    def open_book(self, book, position=None):
        if position is not None:
            self._last = position
        self.open_activity(BookView(self, book))

    def open_cards(self):
        self._last = 0
        self.open_activity(CardsView(self))

    def open_game(self, game, position=None):
        if position is not None:
            self._last = position
        self.open_activity(GAMES[game.kind](self, game))
