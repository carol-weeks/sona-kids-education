# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026  Sona Kids Education contributors
"""Shared widgets and helpers: settings, progress, sections, quizzes, lessons."""

import json
import os
import re
import weakref

import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Atk", "1.0")
from gi.repository import Atk, GLib, Gtk  # noqa: E402


# --------------------------------------------------------------------------
# Persistence
# --------------------------------------------------------------------------
def data_dir():
    path = os.path.join(GLib.get_user_data_dir(), "sona-kids-education")
    os.makedirs(path, exist_ok=True)
    return path


def load_json(path, default):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return default


def save_json(path, value):
    """Write atomically so a crash or power cut never corrupts saved data."""
    try:
        tmp = path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(value, fh, indent=2)
        os.replace(tmp, path)
        return True
    except OSError:
        return False


_READER = re.compile(r"(^|/)(linda|orca)([-.\d]*)(/|$)")


def _screen_reader_running():
    """True when Linda or Orca is running for this user. Only reads /proc, so
    it can never disturb the screen reader."""
    try:
        pids = [p for p in os.listdir("/proc") if p.isdigit()]
    except OSError:
        return False
    for pid in pids:
        try:
            if os.stat("/proc/" + pid).st_uid != os.getuid():
                continue
            with open("/proc/%s/cmdline" % pid, "rb") as fh:
                args = fh.read().decode("utf-8", "replace").split("\0")
        except OSError:
            continue
        # A Python program: "python3 -I -B /nix/store/x-linda-2026/..."
        for arg in args[:4]:
            if len(arg) < 300 and _READER.search(
                    re.sub(r"/nix/store/[a-z0-9]{32}-", "/", arg)):
                return True
    return False


THEMES = [
    ("standard", "_Standard colors"),
    ("dark", "High contrast: _white on black"),
    ("light", "High contrast: blac_k on white"),
    ("yellow", "High contrast: _yellow on black"),
]

DEFAULT_SETTINGS = {
    "speech": None,  # None = decide on first run (off with a screen reader)
    "rate": 0,
    "text_size": 22,
    "theme": "standard",
    "voice": "",  # the computer's own choice
    "reader": "sarah",  # who reads the stories: see recording.py
    "announce_pages": True,
}


class Settings:
    """Per-user settings, saved to `directory` after every change.
    With directory=None nothing is written (guest mode)."""

    def __init__(self, directory=None):
        self.directory = directory
        self.values = dict(DEFAULT_SETTINGS)
        if directory:
            saved = load_json(os.path.join(directory, "settings.json"), {})
            if saved.pop("story_voices", True) is False:  # version 1.4
                saved.setdefault("reader", "screen")
            self.values.update(saved)
        if self.values["speech"] is None:
            # If a screen reader is running it already speaks, so avoid double speech.
            self.values["speech"] = not _screen_reader_running()

    def get(self, key):
        return self.values[key]

    def set(self, key, value):
        self.values[key] = value
        self.save()

    def reset(self):
        self.values = dict(DEFAULT_SETTINGS)
        self.values["speech"] = not _screen_reader_running()
        self.save()

    def save(self):
        if self.directory:
            save_json(os.path.join(self.directory, "settings.json"),
                      self.values)


class Progress:
    """Per-user progress: best game scores, and games not yet finished.
    Saved immediately after every answer and again when the app exits."""

    def __init__(self, directory=None):
        self.directory = directory
        data = {}
        if directory:
            data = load_json(os.path.join(directory, "progress.json"), {})
        self.quizzes = data.get("quizzes", {})
        self.unfinished = data.get("unfinished", {})
        self.bookmarks = data.get("bookmarks", {})  # learning cards

        # Version 1.0 had one section for both days and months.
        for saved in (self.quizzes, self.unfinished):
            for old, new in (("Days of the week", "Days of the Week"),
                             ("Months of the year", "Months of the Year")):
                value = saved.pop("Days and Months: " + old, None)
                if value is not None:
                    saved.setdefault("%s: %s" % (new, old), value)

    def is_empty(self):
        return not (self.quizzes or self.unfinished)

    def record(self, name, score, total):
        """Keep the best result for a game, and count the tries."""
        old = self.quizzes.get(name)
        pct = round(100 * score / total) if total else 0
        tries = (old or {}).get("tries", 0) + 1
        if old is None or pct >= old["percent"]:
            old = {"score": score, "total": total, "percent": pct}
        self.quizzes[name] = dict(old, tries=tries)
        self.unfinished.pop(name, None)
        self.save()

    def keep_place(self, name, data):
        """Remember a half-done game."""
        self.unfinished[name] = data
        self.save()

    def keep_bookmark(self, name, index):
        self.bookmarks[name] = index
        self.save()

    def forget_place(self, name):
        if self.unfinished.pop(name, None):
            self.save()

    def save(self):
        if self.directory:
            save_json(os.path.join(self.directory, "progress.json"),
                      {"quizzes": self.quizzes,
                       "unfinished": self.unfinished,
                       "bookmarks": self.bookmarks})


# --------------------------------------------------------------------------
# Small widget helpers
# --------------------------------------------------------------------------
def set_a11y(widget, name=None, description=None):
    acc = widget.get_accessible()
    if acc is None:
        return
    if name:
        acc.set_name(name)
    if description:
        acc.set_description(description)


_rows = weakref.WeakSet()
_rows_vertical = False


def button_row():
    """A row of buttons that becomes a column when the text is large."""
    row = Gtk.Box(spacing=8)
    _rows.add(row)
    _turn(row)
    return row


def _turn(row):
    row.set_orientation(Gtk.Orientation.VERTICAL if _rows_vertical
                        else Gtk.Orientation.HORIZONTAL)


def fit_rows(text_size):
    global _rows_vertical
    _rows_vertical = text_size >= 22
    for row in list(_rows):
        _turn(row)


def set_group(box, name):
    """Name a group of controls, so readers say it when focus enters."""
    acc = box.get_accessible()
    acc.set_role(Atk.Role.PANEL)
    acc.set_name(name)


def make_button(label, callback=None, tooltip=None):
    button = Gtk.Button.new_with_mnemonic(label)
    if isinstance(button.get_child(), Gtk.Label):
        button.get_child().set_line_wrap(True)
        button.get_child().set_justify(Gtk.Justification.CENTER)
    if callback:
        button.connect("clicked", callback)
    if tooltip:
        button.set_tooltip_text(tooltip)
        set_a11y(button, description=tooltip)
    return button


def heading(text):
    label = Gtk.Label(xalign=0)
    label.set_markup("<b><big><big>%s</big></big></b>"
                     % GLib.markup_escape_text(text))
    label.set_line_wrap(True)
    label.get_accessible().set_role(Atk.Role.HEADING)
    set_a11y(label, text)
    return label


def make_readable(label):
    """Let the keyboard reach a label. GTK only gives a label the focus when
    it is selectable; then readers can also review it letter by letter."""
    label.set_selectable(True)
    label.set_can_focus(True)


def scroll_to_focus(scroller, box):
    """Keep the focused control on screen, which matters with large text."""
    box.set_focus_vadjustment(scroller.get_vadjustment())
    box.set_focus_hadjustment(scroller.get_hadjustment())


def announce(widget, text):
    """Ask the screen reader (Linda or Orca) to say something."""
    acc = widget.get_accessible()
    for signal, args in (("notification", (text, Atk.Live.ASSERTIVE))
                         if hasattr(Atk, "Live") else ("", ()),
                         ("announcement", (text,))):
        try:
            if signal:
                acc.emit(signal, *args)
                return
        except (TypeError, AttributeError):
            continue


def body_label(text="", focusable=False):
    label = Gtk.Label(label=text, xalign=0)
    label.set_line_wrap(True)
    label.set_max_width_chars(80)
    if focusable:
        make_readable(label)
    return label


def alert_label():
    """A message label. Reachable with Tab so it can be read again; pages
    announce new messages themselves with ctx.tell()."""
    return body_label("", focusable=True)


def reading_view(name):
    """Text to read with the arrow keys. Tab moves on."""
    view = Gtk.TextView()
    view.set_editable(False)
    view.set_cursor_visible(True)
    view.set_accepts_tab(False)
    view.set_wrap_mode(Gtk.WrapMode.WORD)
    view.set_left_margin(8)
    view.set_right_margin(8)
    set_a11y(view, name)
    return view


def letter(i):
    return "ABCDEFGH"[i]


# --------------------------------------------------------------------------
# Section: a page with a menu and one "activity" view at a time
# --------------------------------------------------------------------------
class Section(Gtk.Box):
    key = "section"
    title = "Section"
    intro = ""

    def __init__(self, ctx):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        self.ctx = ctx
        self.set_border_width(18)

        top = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        self.back_button = make_button(
            "_Back", lambda *_: self.back(),
            "Go back. Keyboard shortcut: Escape")
        top.pack_start(self.back_button, False, False, 0)
        top.pack_start(heading(self.title), True, True, 0)
        self.pack_start(top, False, False, 0)

        self.stack = Gtk.Stack()
        self.pack_start(self.stack, True, True, 0)

        self.menu_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL,
                                spacing=10)
        scroller = Gtk.ScrolledWindow()
        scroller.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        scroller.add(self.menu_box)
        scroll_to_focus(scroller, self.menu_box)
        self.stack.add_named(scroller, "menu")
        self._activity = None
        self._holder = None
        self._first = None
        self._intro = self.intro

    # -- menu ---------------------------------------------------------------
    def set_menu(self, intro, items):
        """items: list of (mnemonic label, callback, tooltip)."""
        for child in self.menu_box.get_children():
            self.menu_box.remove(child)
        self._intro = intro
        self._first = None
        set_group(self.menu_box, intro or self.title)
        if intro:
            self.menu_box.pack_start(body_label(intro), False, False, 0)
        for label, callback, tip in items:
            button = make_button(label, lambda _b, cb=callback: cb(), tip)
            self.menu_box.pack_start(button, False, False, 0)
            if self._first is None:
                self._first = button
        self.menu_box.show_all()

    def show_menu(self):
        self.stack.set_visible_child_name("menu")
        if self._first is not None:
            self._first.grab_focus()
        if self.ctx.settings.get("announce_pages"):
            self.ctx.say("%s. %s" % (self.title, self._intro))

    # -- activities ---------------------------------------------------------
    def open_activity(self, widget, focus=None):
        if self._holder is not None:
            self.stack.remove(self._holder)
        self._activity = widget
        self._holder = Gtk.ScrolledWindow()
        self._holder.add(widget)
        scroll_to_focus(self._holder, widget)
        self.stack.add_named(self._holder, "activity")
        self._holder.show_all()
        self.stack.set_visible_child_name("activity")
        if focus is not None:
            focus.grab_focus()
        elif hasattr(widget, "start_focus"):
            widget.start_focus().grab_focus()

    def back(self):
        if self.stack.get_visible_child_name() == "activity":
            self.ctx.speaker.stop()
            self.show_menu()
        else:
            self.ctx.go_home()

    def on_show(self):
        self.show_menu()


class PageSection(Section):
    """A section without sub-activities (settings, progress)."""

    def back(self):
        self.ctx.go_home()

    def build(self):
        raise NotImplementedError

    def on_show(self):
        self.build()
        self.stack.set_visible_child_name("menu")
        self.ctx.say(self.title)
