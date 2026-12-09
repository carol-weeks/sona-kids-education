# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026  Sona Kids Education contributors
"""Learning cards and games.

Focus stays put where it can, and what changed is announced, so that a child
can keep pressing the same key. A wrong answer is never the end: try again.
"""

import random

from gi.repository import Gdk, GLib, Gtk

from .common import (alert_label, body_label, button_row, heading,
                     make_button, set_a11y, set_group)
from .content import SOUNDS, sounds, spelled
from .model import Card, Question
from .picture import Picture
from .recording import path_of

PRAISE = ["Great job!", "You got it!", "Wonderful!", "Yes!", "Super!"]


def stars(score, total):
    return 3 if score == total else 2 if score * 4 >= total * 3 else 1


def star_words(n):
    return "%d star%s" % (n, "" if n == 1 else "s")


class CardsView(Gtk.Box):
    """Press Next, or the right arrow, to meet each card."""

    def __init__(self, section, start=None):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        self.section = section
        self.ctx = section.ctx
        self.cards = section.category.cards
        if start is None:
            start = self.ctx.progress.bookmarks.get(section.title, 0)
        self.index = min(start, len(self.cards) - 1)
        self.counter = body_label()
        self.title_label = heading("")
        self.text = body_label(focusable=True)
        self.picture = Picture()
        row = button_row()
        self.next_btn = make_button("_Next", lambda *_: self.move(1),
                                    "The right arrow key works too")
        self.prev_btn = make_button("Go _back one", lambda *_: self.move(-1),
                                    "The left arrow key works too")
        hear = make_button("_Hear it again", lambda *_: self.hear())
        for b in (self.next_btn, self.prev_btn, hear):
            row.pack_start(b, False, False, 0)
        for w in (self.counter, self.title_label, self.picture, self.text,
                  row):
            self.pack_start(w, w is self.picture, True, 0)
        self.connect("key-press-event", self.on_key)
        self.show_card(self.intro())

    def intro(self):
        return ""

    def mark(self):
        self.ctx.progress.keep_bookmark(self.section.title, self.index)

    def start_focus(self):
        return self.next_btn

    def show_card(self, before=""):
        card = self.cards[self.index]
        self.counter.set_text("%d of %d" % (self.index + 1, len(self.cards)))
        self.title_label.set_markup("<b><big><big>%s</big></big></b>"
                                    % GLib.markup_escape_text(card.title))
        set_a11y(self.title_label, card.title)
        self.text.set_text(card.text)
        set_a11y(self.text, "%s. %s" % (card.title, card.text))
        self.picture.show_card(card)
        self.mark()
        self.ctx.tell(before + self.words())

    def words(self):
        card = self.cards[self.index]
        return "%s. %s" % (card.title, card.text)

    def move(self, step):
        self.index = (self.index + step) % len(self.cards)
        self.show_card()

    def hear(self):
        self.ctx.tell(self.words())

    def on_key(self, _w, event):
        if event.keyval in (Gdk.KEY_Right, Gdk.KEY_Left) and \
                not self.text.is_focus():  # there, arrows review letters
            self.move(1 if event.keyval == Gdk.KEY_Right else -1)
            return True
        return False


class AnyKeyView(CardsView):
    """For the littlest children: any key at all does something nice."""

    def __init__(self, section, _game=None):
        self.order = []
        super().__init__(section, start=0)
        self.next_btn.set_label("_Press me")
        self.next_btn.set_use_underline(True)

    def intro(self):
        return "Press any key! "

    def mark(self):
        pass  # playing does not move the learning bookmark

    def move(self, step):
        if step > 0:  # a fresh surprise, with no repeats until all are heard
            if not self.order:
                self.order = [i for i in range(len(self.cards))
                              if i != self.index]
                random.shuffle(self.order)
            self.index = self.order.pop()
        else:
            self.index = (self.index - 1) % len(self.cards)
        self.show_card()

    def on_key(self, w, event):
        if event.state & (Gdk.ModifierType.CONTROL_MASK |
                          Gdk.ModifierType.MOD1_MASK):
            return False
        char = chr(Gdk.keyval_to_unicode(event.keyval) or 0)
        if not char.isprintable() or char == " ":  # Space presses the button
            return super().on_key(w, event)
        for i, card in enumerate(self.cards):
            # In Letters, B tells about B. In Numbers, 3 tells about 3.
            if str(card.picture[1]) == char.upper():
                self.index = i
                self.show_card()
                return True
        self.move(1)
        return True


class BookView(Gtk.Box):
    """A book, read aloud page by page or all at once."""

    def __init__(self, section, book):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        self.section = section
        self.ctx = section.ctx
        self.book = book
        self.name = "%s: %s" % (section.title, book.title)
        mark = self.ctx.progress.bookmarks.get(self.name, 0)
        # A book that was finished starts from the beginning.
        self.reading = None  # set while the whole book is being read
        self.index = mark if mark < len(book.pages) - 1 else 0
        many = len(book.pages) > 1
        self.counter = body_label()
        self.picture = Picture()
        self.text = body_label(focusable=True)
        self.next_btn = make_button("_Next page", lambda *_: self.move(1),
                                    "The right arrow key works too")
        self.next_btn.set_size_request(-1, 56)
        whole = make_button(
            "_Read the whole book to me" if many else "_Read it to me again",
            lambda *_: self.read_all())
        stop = make_button("_Stop reading",
                           lambda *_: self.stop())
        self.prev_btn = make_button("Go _back one page",
                                    lambda *_: self.move(-1),
                                    "The left arrow key works too")
        again = make_button("_Hear this page again", lambda *_: self.hear())
        items = [heading(book.title), self.picture, self.counter, self.text]
        items += [self.next_btn, whole, stop, self.prev_btn, again] if many \
            else [whole, stop]
        if book.game:
            items.append(make_button(
                "Answer _questions, and earn stars",
                # After the click ends, as the button itself goes away.
                lambda *_: GLib.idle_add(self.ask)))
        for w in items:
            self.pack_start(w, w is self.picture, True, 0)
        self.first = self.next_btn if many else whole
        self.connect("key-press-event", self.on_key)
        self.show_page(book.title + ". ")

    def start_focus(self):
        return self.first

    def stop(self):
        self.reading = None
        self.ctx.speaker.stop()

    def ask(self):
        self.ctx.speaker.stop()
        self.section.open_game(self.book.game)
        return False

    def show_page(self, before="", speak=True):
        picture, words = self.book.pages[self.index]
        total = len(self.book.pages)
        self.counter.set_text("Page %d of %d" % (self.index + 1, total))
        self.text.set_text(words)
        set_a11y(self.text, words)
        self.picture.show_card(Card(self.book.title, "", ("emoji", picture)))
        self.next_btn.set_label("_Next page" if self.index < total - 1
                                else "Start the book _again")
        self.next_btn.set_use_underline(True)
        self.ctx.progress.keep_bookmark(self.name, self.index)
        if speak:
            self.read_page(before)

    def recordings(self, pages):
        reader = self.ctx.settings.get("reader")
        return [path_of(reader, self.book.title, p) for p in pages]

    def read_page(self, before=""):
        speaker, reader = self.ctx.speaker, self.ctx.settings.get("reader")
        # Let a screen reader finish naming the button first.
        delay = 0 if speaker.enabled else 1.2
        if reader == "screen" or not speaker.available:
            self.ctx.tell(before + self.book.pages[self.index][1])
            return
        speaker.stop()
        if reader != "cast" and speaker.player.play(
                self.recordings([self.index]), delay=delay):
            return
        pieces = list(self.book.parts[self.index])
        if before:
            pieces.insert(0, ("n", before))
        speaker.tell_story(pieces, delay=delay)

    def turn(self, page, reading):
        """Turn a page by itself, for those who are looking."""
        if reading is self.reading and self.get_mapped():
            self.index = page
            self.show_page(speak=False)
        return False

    def move(self, step):
        self.reading = None
        self.index = (self.index + step) % len(self.book.pages)
        self.show_page()

    def hear(self):
        self.read_page()

    def read_all(self):
        """Read every page, turning them along the way."""
        speaker, reader = self.ctx.speaker, self.ctx.settings.get("reader")
        speaker.stop()
        self.reading = reading = object()
        if reader == "screen" or not speaker.available:
            self.ctx.tell(self.book.words())
            return
        if reader != "cast" and speaker.player.play(
                self.recordings(range(len(self.book.pages))),
                lambda n: self.turn(n, reading)):
            return
        pieces, pages = [("n", self.book.title)], [0]
        for number, parts in enumerate(self.book.parts):
            pieces += parts
            pages += [number] * len(parts)
        speaker.tell_story(
            pieces, lambda n: GLib.idle_add(self.turn, pages[n], reading))

    def on_key(self, _w, event):
        if event.keyval in (Gdk.KEY_Right, Gdk.KEY_Left) and \
                len(self.book.pages) > 1 and not self.text.is_focus():
            self.move(1 if event.keyval == Gdk.KEY_Right else -1)
            return True
        return False


class GameView(Gtk.Box):
    """What all games share: rounds, score, saving and the end."""

    def __init__(self, section, game):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        self.section = section
        self.ctx = section.ctx
        self.game = game
        self.name = "%s: %s" % (section.title, game.title)
        saved = self.ctx.progress.unfinished.get(self.name)
        self.resumed = bool(saved)
        if saved:
            self.rounds = [self.unpack(x) for x in saved["rounds"]]
            self.index, self.score = saved["index"], saved["score"]
        else:
            self.rounds, self.index, self.score = game.make(), 0, 0
        self.first_try = True
        self.right = False   # this round has been answered
        self.over = False
        self.counter = body_label()
        self.question = body_label(focusable=True)
        self.body = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        self.message = alert_label()
        self.next_btn = make_button("_Next", lambda *_: self.on_next())
        self.result = alert_label()
        self.again_btn = make_button("_Play again", lambda *_: self.again())
        self.exit_btn = make_button("Back to the _menu",
                                    lambda *_: section.back())
        for w in (self.counter, self.question, self.body, self.message,
                  self.next_btn, self.result, self.again_btn, self.exit_btn):
            w.show()
            w.set_no_show_all(True)
            self.pack_start(w, False, False, 0)
        for w in (self.next_btn, self.result, self.again_btn):
            w.hide()
        self.build()
        self.show_round()

    # -- for each kind of game ----------------------------------------------
    @staticmethod
    def pack(item):
        return item

    @staticmethod
    def unpack(item):
        return item

    def build(self):
        pass

    def ask(self):
        """Set up the round and return the question in words."""
        raise NotImplementedError

    def answer_widget(self):
        """The control that should have the focus, or None for the
        question itself."""
        return None

    # -- rounds -------------------------------------------------------------
    @property
    def item(self):
        return self.rounds[self.index]

    def start_focus(self):
        return self.answer_widget() or self.question

    def show_round(self):
        self.first_try, self.right = True, False
        self.message.set_text("")
        self.next_btn.hide()
        text = self.ask()
        where = "Question %d of %d" % (self.index + 1, len(self.rounds))
        self.counter.set_text(where)
        self.question.set_text(text)
        set_a11y(self.question, "%s. %s" % (where, text))
        spoken = "%s. %s" % (where, text)
        if self.resumed:
            self.resumed = False
            spoken = "Welcome back. " + spoken
        widget = self.answer_widget()
        if widget is None:
            self.question.grab_focus()
            self.ctx.say(spoken + self.extra_words())
        else:
            widget.grab_focus()
            self.ctx.tell(spoken)

    def extra_words(self):
        return ""

    def wrong(self, text):
        self.first_try = False
        self.message.set_text(text)
        self.ctx.tell(text)

    def correct(self, text):
        self.right = True
        if self.first_try:
            self.score += 1
        last = self.index == len(self.rounds) - 1
        # Saved now, so nothing is lost if the app closes suddenly.
        if last:
            self.ctx.progress.record(self.name, self.score, len(self.rounds))
        else:
            self.ctx.progress.keep_place(self.name, {
                "index": self.index + 1, "score": self.score,
                "rounds": [self.pack(x) for x in self.rounds]})
        text = "%s %s" % (random.choice(PRAISE), text)
        self.message.set_text(text)
        self.next_btn.set_label("See my _stars" if last else "_Next")
        self.next_btn.set_use_underline(True)
        self.next_btn.show()
        self.next_btn.grab_focus()
        self.ctx.tell(text)

    def on_next(self):
        if self.index + 1 < len(self.rounds):
            self.index += 1
            self.show_round()
            return
        self.over = True
        n = stars(self.score, len(self.rounds))
        text = "Hooray! You finished, and you earned %s! You got %d out of " \
            "%d on the first try." % (star_words(n), self.score,
                                      len(self.rounds))
        for w in (self.counter, self.question, self.body, self.message,
                  self.next_btn):
            w.hide()
        self.result.set_text("★ " * n + "\n" + text)
        set_a11y(self.result, text)
        self.result.show()
        self.again_btn.show()
        self.result.grab_focus()
        self.ctx.say(text)

    def again(self):
        self.ctx.progress.forget_place(self.name)
        self.section.open_game(self.game)


class QuizGame(GameView):
    """Pick one of three big buttons. Keys 1 to 3 and A to C work too."""

    @staticmethod
    def pack(q):
        return [q.text, q.choices, q.answer, q.praise]

    @staticmethod
    def unpack(x):
        return Question(*x)

    def build(self):
        self.buttons = []
        self.connect("key-press-event", self.on_key)

    def ask(self):
        for b in self.body.get_children():
            self.body.remove(b)
        self.buttons = []
        set_group(self.body, "Answers")
        for i, choice in enumerate(self.item.choices):
            b = self.choice_button(i, choice)
            b.connect("clicked", lambda _b, i=i: self.choose(i))
            # So that children who cannot read yet hear each choice.
            b.connect("focus-in-event", lambda _b, _e, c=choice:
                      self.ctx.say(c) if not self.right else None)
            b.show_all()
            self.body.pack_start(b, False, False, 0)
            self.buttons.append(b)
        return self.item.text

    def choice_button(self, i, choice):
        b = make_button("%d. %s" % (i + 1, choice))
        b.set_size_request(-1, 56)
        return b

    def extra_words(self):
        return " " + " ".join("%d: %s." % (i + 1, c)
                              for i, c in enumerate(self.item.choices))

    def choose(self, i):
        if self.right or self.over:
            return
        if i == self.item.answer:
            self.correct(self.item.praise)
        else:
            self.wrong("Not %s. Try again!" % self.item.choices[i])

    def on_key(self, _w, event):
        if event.state & (Gdk.ModifierType.CONTROL_MASK |
                          Gdk.ModifierType.MOD1_MASK):
            return False
        char = chr(Gdk.keyval_to_unicode(event.keyval) or 0).lower()
        for keys in ("123", "abc"):
            i = keys.find(char)
            if 0 <= i < len(self.buttons) and not self.right \
                    and not self.over:
                self.buttons[i].grab_focus()
                self.choose(i)
                return True
        return False


class FindGame(QuizGame):
    """Pick one of two pictures. Each is named for those who listen."""

    def choice_button(self, i, choice):
        card = next(c for c in self.section.category.cards
                    if c.title == choice)
        picture = Picture(200, 130)
        picture.show_card(card)
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        box.pack_start(picture, True, True, 0)
        box.pack_start(Gtk.Label(label="%d. %s" % (i + 1, choice)),
                       False, False, 0)
        b = Gtk.Button()
        b.add(box)
        set_a11y(b, "%d. %s" % (i + 1, choice))
        return b


class KeyGame(GameView):
    """Find a letter or number on the keyboard."""

    def build(self):
        self.entry = Gtk.Entry()
        set_a11y(self.entry, "Press the key here")
        self.entry.connect("changed", self.on_changed)
        label = Gtk.Label.new_with_mnemonic("Press the _key here:")
        label.set_xalign(0)
        label.set_mnemonic_widget(self.entry)
        for w in (label, self.entry):
            w.show()
            self.body.pack_start(w, False, False, 0)
        self.hear_btn = make_button("_Hear it again",
                                    lambda *_: self.hear())
        self.hear_btn.show_all()
        self.body.pack_start(self.hear_btn, False, False, 0)

    def ask(self):
        self.entry.set_text("")
        return "Find the %s %s." % (
            "number" if self.item.isdigit() else "letter", self.item)

    def answer_widget(self):
        return self.entry

    def hear(self):
        self.entry.grab_focus()
        self.ctx.tell(self.ask())

    def on_changed(self, entry):
        key = entry.get_text()[-1:].upper()
        if not key:
            return
        if self.right or not key.strip():
            GLib.idle_add(entry.set_text, "")
            return
        GLib.idle_add(self.check, key)

    def check(self, key):
        self.entry.set_text("")
        if self.right:
            return False
        if key == self.item:
            self.correct("You found %s." % key)
        else:
            self.wrong("That was %s. Find %s." % (key, self.item))
        return False


class SpellGame(KeyGame):
    """Type a word, one letter at a time."""

    def build(self):
        self.place = 0
        self.so_far = body_label(focusable=True)
        self.so_far.show()
        self.body.pack_start(self.so_far, False, False, 0)
        super().build()
        for text, fn in (("_Sound it out", self.sound),
                         ("Give me a h_int", self.hint)):
            b = make_button(text, lambda _b, fn=fn: fn())
            b.show_all()
            self.body.pack_start(b, False, False, 0)

    def ask(self):
        self.entry.set_text("")
        self.set_place(0)
        return "Spell %s." % self.item

    def hear(self):  # without starting the word over
        self.back_to_typing("Spell %s. Letter %d." % (
            self.item, self.place + 1))

    def set_place(self, n):
        self.place = n
        done = self.item[:n].upper()
        self.so_far.set_text("  ".join(
            list(done) + ["_"] * (len(self.item) - n)))
        set_a11y(self.so_far, "So far: %s" % (", ".join(done) or "nothing"))

    def back_to_typing(self, text):
        if not self.right:
            self.entry.grab_focus()
            self.ctx.tell(text)

    def sound(self):
        self.back_to_typing("%s. %s." % (sounds(self.item), self.item))

    def hint(self):
        self.first_try = False
        self.back_to_typing("The next letter is %s."
                            % self.item[self.place].upper())

    def check(self, key):
        self.entry.set_text("")
        if self.right:
            return False
        want = self.item[self.place].upper()
        if key != want:
            self.wrong("That was %s. Try again. Listen: %s." % (
                key, SOUNDS[want.lower()]))
            return False
        self.set_place(self.place + 1)
        if self.place == len(self.item):
            self.correct("%s spells %s." % (spelled(self.item), self.item))
        else:
            self.message.set_text("")
            self.ctx.tell("%s. Good! What is next?" % key)
        return False


class CountGame(GameView):
    """Press a button as many times as the number asked for."""

    def build(self):
        self.count = 0
        self.number = body_label()
        self.count_btn = make_button("_Count", lambda *_: self.add_one(),
                                     "Press Space to count one more")
        self.count_btn.set_size_request(-1, 72)
        self.done_btn = make_button("I am _done", lambda *_: self.done())
        self.zero_btn = make_button("_Start counting again",
                                    lambda *_: self.zero())
        for w in (self.number, self.count_btn, self.done_btn, self.zero_btn):
            w.show_all()
            self.body.pack_start(w, False, False, 0)

    def ask(self):
        self.set_count(0)
        return "Count to %d. Press Count %d time%s, then press I am done." % (
            self.item, self.item, "" if self.item == 1 else "s")

    def answer_widget(self):
        return self.count_btn

    def set_count(self, n):
        self.count = n
        self.number.set_text("You counted: %d  %s" % (n, "● " * n))
        set_a11y(self.number, "You counted %d" % n)

    def add_one(self):
        if not self.right:
            self.set_count(self.count + 1)
            self.ctx.tell(str(self.count))

    def zero(self):
        if not self.right:
            self.set_count(0)
            self.count_btn.grab_focus()
            self.ctx.tell("Zero. Count to %d." % self.item)

    def done(self):
        if self.right:
            return
        if self.count == self.item:
            self.correct("You counted to %d." % self.item)
            return
        told = self.count
        self.set_count(0)
        self.count_btn.grab_focus()
        self.wrong("You counted to %d. Let's count to %d. Start again!" % (
            told, self.item))


GAMES = {"quiz": QuizGame, "keys": KeyGame, "count": CountGame,
         "find": FindGame, "spell": SpellGame, "any": AnyKeyView}
