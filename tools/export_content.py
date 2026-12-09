#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Write mobile/www/content.js, so that the Android and Windows versions teach
the same things as the Linux version. Run after changing content.py."""
import json
import os
import random
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)
sys.dont_write_bytecode = True
random.seed(1)  # the same file every time

from sona_kids_education import __version__  # noqa: E402
from sona_kids_education.content import (ABC, CATEGORIES, LETTERS, SOUNDS,  # noqa: E402
                                         WORD_LIST, sounds)

from sona_kids_education.recording import slug  # noqa: E402


def game(g):
    out = {"title": g.title, "tip": g.tip, "kind": g.kind, "little": g.little,
           "book": g.book}
    if g.kind in ("quiz", "find"):
        # A big pool of the questions that the Linux version makes up.
        pool = {}
        for _ in range(60):
            made = g.make()
            for q in made:
                pool.setdefault((q.text, q.choices[q.answer]), q)
        out["rounds"] = len(made)
        out["pool"] = [{"q": q.text, "c": q.choices, "a": q.answer,
                        "e": q.praise} for q in pool.values()]
    elif g.kind == "count":
        out["pool"] = list(range(1, 11))
    elif g.kind == "spell":
        out["pool"] = WORD_LIST
    elif g.kind == "keys":
        digits = g.make()[0].isdigit()
        out["pool"] = [str(n) for n in range(10)] if digits else ABC
    out.setdefault("rounds", 8)
    return out


data = {"version": __version__, "sounds": SOUNDS,
        "parts": {w: sounds(w) for w in WORD_LIST},
        "braille": {x: LETTERS[x][2] for x in ABC},
        "categories": [{
            "name": c.name, "desc": c.description, "learn": c.learn,
            "cards": [{"t": k.title, "x": k.text, "p": k.picture}
                      for k in c.cards],
            "games": [game(g) for g in c.games],
            "books": [{"t": b.title, "pages": b.pages, "parts": b.parts, "rhyme": b.rhyme,
                       "files": ["%s-%d.ogg" % (slug(b.title), n + 1)
                                 for n in range(len(b.pages))],
                       "game": b.game.title if b.game else None}
                      for b in c.books]} for c in CATEGORIES]}
with open(os.path.join(ROOT, "mobile", "www", "content.js"), "w",
          encoding="utf-8") as fh:
    fh.write("// Made by tools/export_content.py. GPL-3.0-or-later.\n")
    fh.write("const CONTENT = %s;\n" % json.dumps(data, ensure_ascii=False))
print("content.js written")
