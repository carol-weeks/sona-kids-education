# SPDX-License-Identifier: GPL-3.0-or-later
"""Plays every game in the real window. Needs a (hidden) display:
python tests/smoke_gui.py [folder for pictures]"""
import os
import sys
import tempfile
import time
import traceback

os.environ["SONA_EDUCATION_SILENT"] = "1"
os.environ["XDG_DATA_HOME"] = tempfile.mkdtemp(prefix="sonakids-")
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import gi  # noqa: E402

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
from gi.repository import Gdk, Gtk  # noqa: E402

from sona_kids_education import app as sona  # noqa: E402
from sona_kids_education.accounts import UserStore  # noqa: E402
from sona_kids_education.common import Progress  # noqa: E402
from sona_kids_education.content import CATEGORIES  # noqa: E402

failed = True


def pump(seconds=0):
    end = time.time() + seconds
    while Gtk.events_pending() or time.time() < end:
        Gtk.main_iteration_do(False)


def widgets(root):
    yield root
    if isinstance(root, Gtk.Container):
        for child in root.get_children():
            yield from widgets(child)


def unlabelled(win):
    for w in widgets(win):
        if w.get_mapped() and w.get_can_focus() and isinstance(
                w, (Gtk.Button, Gtk.Entry, Gtk.Scale)):
            assert w.get_accessible().get_name(), w


def answer(view, right=True):
    pump()
    kind = view.game.kind
    if kind in ("quiz", "find"):
        assert view.question.is_focus()
        assert len(view.buttons) == len(view.item.choices) and all(
            b.get_mapped() for b in view.buttons)
        a = view.item.answer
        view.buttons[a if right else (a + 1) % len(view.buttons)].clicked()
    elif kind == "keys":
        assert view.entry.is_focus() and view.entry.get_mapped()
        view.entry.set_text(view.item.lower() if right else "?")
    elif kind == "spell":
        assert view.entry.is_focus()
        for x in view.item if right else "?":
            view.entry.set_text(x)
            pump()
            assert view.entry.get_text() == ""
    else:
        assert view.count_btn.is_focus()
        for _ in range(view.item if right else view.item + 1):
            view.count_btn.clicked()
        view.done_btn.clicked()
    pump()
    assert view.right == right, view.item
    if right:
        assert view.next_btn.is_focus()


def play(view):
    while not view.over:
        answer(view)
        view.next_btn.clicked()
    assert "3 stars" in view.result.get_text()
    pump()
    assert view.result.is_focus()


def check_questions():
    for c in CATEGORIES:
        for g in c.games:
            for _ in range(300 if g.kind in ("quiz", "find") else 0):
                for q in g.make():
                    assert len(set(q.choices)) == (2 if g.little else 3), q.text
                    assert not q.praise.endswith(".."), q.praise
                    assert "None" not in q.text


def run(application):
    check_questions()
    win = sona.Window(application)
    win.present()
    pump()
    win.create_profile("Sam", "secret1")
    pump()
    unlabelled(win)
    win.sign_out()
    win.sections["login"].choose("Sam")
    assert win.sections["login"].view == "pin"
    win.sign_in("Sam")

    heard = []
    tell = win.tell
    win.tell = lambda t: (heard.append(t), tell(t))

    # Leave in the middle of each kind of game, and come back.
    for key, n in (("letters", 3), ("letters", 4), ("numbers", 3),
                   ("words", 3), ("shapes", 1)):
        section = win.sections[key]
        game = section.category.games[n]
        win.open_section(key)
        section.open_game(game, n + 1)
        answer(section._activity, right=False)
        answer(section._activity) if game.kind not in ("quiz", "find") else \
            section._activity.choose(section._activity.item.answer)
        section._activity.on_next()
        section.back()
        pump()
        assert "question 2" in win.get_focus().get_label()
        win.progress = Progress(UserStore().user_dir("Sam"))
        section.open_game(game)
        assert section._activity.index == 1 and section._activity.score == 0
        section._activity.again()
        assert section._activity.index == 0

    count = 0
    for c in CATEGORIES:
        section = win.sections[c.key]
        win.open_section(c.key)
        pump()
        assert win.stack.get_visible_child() is section
        unlabelled(win)
        books = section.menu_box.get_children()[-len(c.books):] \
            if c.books else []
        for n, book in enumerate(c.books):
            at = section.menu_box.get_children().index(books[n]) if n == 0 \
                else at + 1
            section.menu_box.get_children()[at].clicked()
            view = section._activity
            pump()
            unlabelled(win)
            assert view.first.is_focus()
            assert view.picture.get_mapped()
            assert heard[-1] == "%s. %s" % (book.title, book.pages[0][1])
            for page in book.pages[1:]:
                view.next_btn.clicked()
                assert heard[-1] == page[1] and view.first.is_focus()
            view.read_all()
            section.back()
            pump()
            assert win.get_focus() is section.menu_box.get_children()[at]
            if book.game:
                section.open_book(book)
                section._activity.ask()
                play(section._activity)
                count += 1
                section.back()
                assert "3 stars" in section.menu_box.get_children()[
                    at].get_label()
        if not c.cards:
            section.back()
            continue
        section.menu_box.get_children()[1].clicked()
        view = section._activity
        for card in c.cards:
            pump()
            assert view.next_btn.is_focus()
            assert heard[-1] == "%s. %s" % (card.title, card.text), heard[-1]
            view.next_btn.clicked()
        assert view.index == 0
        section.back()
        for n, game in enumerate(c.games, 1):
            section.menu_box.get_children()[1 + n].clicked()
            if game.kind == "any":
                view = section._activity
                pump(0.1)
                unlabelled(win)
                assert view.next_btn.is_focus()
                assert heard[-1].startswith("Press any key!")
                told = set()
                for _ in c.cards[1:]:
                    view.next_btn.clicked()
                    told.add(heard[-1])
                assert len(told) == len(c.cards) - 1
                if c.key == "letters":
                    e = Gdk.Event.new(Gdk.EventType.KEY_PRESS)
                    e.key.keyval = Gdk.KEY_m
                    assert view.on_key(view, e.key)
                    assert "letter M" in heard[-1]
                section.back()
                continue
            play(section._activity)
            unlabelled(win)
            count += 1
            section.back()
            pump()
            assert win.get_focus() is section.menu_box.get_children()[1 + n]
            assert "3 stars" in win.get_focus().get_label()
        section.back()
        assert win.stack.get_visible_child_name() == "home"
    saved = Progress(UserStore().user_dir("Sam"))
    assert len(saved.quizzes) == count and not saved.unfinished
    win.open_section("progress")
    assert "%d stars in all" % (3 * count) in \
        win.sections["progress"].summary
    for theme in ("dark", "light", "yellow", "standard"):
        win.settings.set("theme", theme)
        win.apply_style()
        for page in ("progress", "settings"):
            win.open_section(page)
            pump()
            unlabelled(win)
    for c in CATEGORIES:
        for b in c.books:
            assert len(b.parts) == len(b.pages)
            for parts, (_p, words) in zip(b.parts, b.pages):
                assert " ".join(w for _r, w in parts).split() == \
                    words.replace('"', " ").split(), words
    if len(sys.argv) > 1:
        shapes = win.sections["shapes"]
        for name, fn in (
                ("home", win.go_home),
                ("letter", lambda: (win.open_section("letters"),
                                    win.sections["letters"].open_cards())),
                ("number", lambda: (win.progress.keep_bookmark("Numbers", 13),
                                    win.open_section("numbers"),
                                    win.sections["numbers"].open_cards())),
                ("crescent", lambda: (
                    win.progress.keep_bookmark("Shapes", 11),
                    win.open_section("shapes"), shapes.open_cards())),
                ("heart", lambda: shapes._activity.move(7)),
                ("game", lambda: shapes.open_game(shapes.category.games[1])),
                ("animal", lambda: (win.open_section("animals"),
                                    win.sections["animals"].open_cards())),
                ("story", lambda: (win.open_section("stories"),
                                   win.sections["stories"].open_book(
                                       CATEGORIES[-1].books[8]))),
                ("rhyme", lambda: (win.open_section("rhymes"),
                                   win.sections["rhymes"].open_book(
                                       CATEGORIES[-2].books[0]))),
                ("word", lambda: (win.open_section("words"),
                                  win.sections["words"].open_cards())),
                ("spell", lambda: win.sections["words"].open_game(
                    win.sections["words"].category.games[3]))):
            fn()
            pump(1)
            w = win.get_window()
            Gdk.pixbuf_get_from_window(
                w, 0, 0, w.get_width(), w.get_height()).savev(
                os.path.join(sys.argv[1], name + ".png"), "png", [], [])
    win.sign_out()
    win.sign_in(None)
    win.open_section("progress")
    global failed
    failed = False
    print("ALL OK, %d games played" % count)


class TestApp(Gtk.Application):
    def __init__(self):
        super().__init__(application_id="org.sona.KidsEducation.Smoke")

    def do_activate(self):
        try:
            run(self)
        except Exception:
            traceback.print_exc()
        self.quit()


TestApp().run([])
sys.exit(1 if failed else 0)
