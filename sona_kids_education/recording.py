# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026  Sona Kids Education contributors
"""Plays the recorded stories, which were read by A.I. voices."""

import os
import re

FOLDER = os.path.join(os.path.dirname(__file__), "audio")

# Who can read: (key, words to show). The first four are recordings.
NARRATORS = [("sarah", "A.I. voice Sarah, an American woman"),
             ("michael", "A.I. voice Michael, an American man"),
             ("emma", "A.I. voice Emma, a British woman"),
             ("george", "A.I. voice George, a British man")]
READERS = NARRATORS + [("cast", "The computer's own voices"),
                       ("screen", "My screen reader")]

try:
    import gi
    gi.require_version("Gst", "1.0")
    from gi.repository import GLib, Gst
    Gst.init(None)
except (ImportError, ValueError):
    Gst = None


def slug(title):
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")


def path_of(narrator, title, page):
    """The uncompressed .wav if it was installed that way, else the .ogg."""
    name = os.path.join(FOLDER, narrator, "%s-%d" % (slug(title), page + 1))
    return name + (".wav" if os.path.exists(name + ".wav") else ".ogg")


class Player:
    """Plays a list of files, one after another."""

    def __init__(self):
        self.pipe = None
        self.timer = 0
        self.available = Gst is not None and (
            not os.environ.get("SONA_EDUCATION_SILENT"))

    def play(self, files, on_file=None, delay=0):
        """False if it cannot be played."""
        self.stop()
        if not self.available or not all(os.path.exists(f) for f in files):
            return False
        if self.pipe is None:
            self.pipe = Gst.ElementFactory.make("playbin", None)
            if self.pipe is None:
                self.available = False
                return False
            if os.environ.get("SONA_NO_SOUND"):  # for tests: no sound, but
                sink = Gst.ElementFactory.make("fakesink", None)
                sink.set_property("sync", True)  # it takes as long
                self.pipe.set_property("audio-sink", sink)
            bus = self.pipe.get_bus()
            bus.add_signal_watch()
            bus.connect("message::eos", lambda *_: self.next())
            bus.connect("message::error", lambda *_: self.stop())
        self.files = list(files)
        self.number = -1
        self.on_file = on_file
        if delay:
            self.timer = GLib.timeout_add(int(delay * 1000), self.begin)
        else:
            self.next()
        return True

    def begin(self):
        self.timer = 0
        self.next()
        return False

    def next(self):
        self.pipe.set_state(Gst.State.NULL)
        self.number += 1
        if self.number >= len(self.files):
            return
        if self.on_file:
            self.on_file(self.number)
        self.pipe.set_property("uri", Gst.filename_to_uri(
            self.files[self.number]))
        self.pipe.set_state(Gst.State.PLAYING)

    def stop(self):
        if self.timer:
            GLib.source_remove(self.timer)
            self.timer = 0
        if self.pipe is not None:
            self.files = []
            self.number = 0
            self.pipe.set_state(Gst.State.NULL)
