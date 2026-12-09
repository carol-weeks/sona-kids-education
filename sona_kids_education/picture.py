# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026  Sona Kids Education contributors
"""Big, clear pictures. Everything in them is also said in words."""

import math

import gi

gi.require_version("Gtk", "3.0")
gi.require_version("PangoCairo", "1.0")
from gi.repository import Atk, Gdk, Gtk, Pango, PangoCairo  # noqa: E402

from .content import LETTERS  # noqa: E402

INK = (0.04, 0.16, 0.42)
SIDES = {"triangle": 3, "pentagon": 5, "hexagon": 6, "octagon": 8}


class Picture(Gtk.DrawingArea):
    def __init__(self, width=260, height=240):
        super().__init__()
        self.card = None
        self.set_size_request(width, height)
        self.get_accessible().set_role(Atk.Role.IMAGE)
        self.connect("draw", self.on_draw)

    def show_card(self, card):
        self.card = card
        self.get_accessible().set_name("Picture: " + card.title)
        self.queue_draw()

    def on_draw(self, _widget, cr):
        w, h = self.get_allocated_width(), self.get_allocated_height()
        cr.set_source_rgb(1, 1, 1)
        cr.paint()
        kind, value = self.card.picture
        cr.translate(w / 2, h / 2)
        r = min(w, h) / 2 - 16
        cr.set_source_rgb(*INK)
        getattr(self, "draw_" + kind)(cr, r, value)
        return False

    def words(self, cr, text, size, x=0, y=0):
        cr.select_font_face("sans-serif", 0, 1)
        cr.set_font_size(size)
        e = cr.text_extents(text)
        cr.move_to(x - e.width / 2 - e.x_bearing, y - e.height / 2 - e.y_bearing)
        cr.show_text(text)

    def draw_letter(self, cr, r, x):
        self.words(cr, "%s %s" % (x, x.lower()), r, -r * 0.6)
        on = LETTERS[x][2].split()
        for n in range(6):  # a braille cell, dots 1 to 3 on the left
            cx = r * 1.05 + (n // 3) * r * 0.5
            cy = (n % 3 - 1) * r * 0.5
            cr.new_path()
            cr.arc(cx, cy, r * (0.17 if str(n + 1) in on else 0.05), 0, 7)
            cr.fill()

    def draw_number(self, cr, r, n):
        self.words(cr, str(n), r * 1.1, -r * 0.9)
        for i in range(n):  # rows of five
            cr.new_path()
            cr.arc(r * 0.2 + (i % 5) * r * 0.32,
                   (i // 5 - 1.5) * r * 0.36, r * 0.12, 0, 7)
            cr.fill()

    def draw_color(self, cr, r, value):
        c = Gdk.RGBA()
        c.parse(value)
        cr.arc(0, 0, r, 0, 7)
        cr.set_source_rgb(c.red, c.green, c.blue)
        cr.fill_preserve()
        cr.set_source_rgb(0, 0, 0)
        cr.set_line_width(4)
        cr.stroke()

    def draw_emoji(self, cr, r, text, x=0):
        layout = PangoCairo.create_layout(cr)
        font = Pango.FontDescription("Noto Color Emoji, sans-serif")
        font.set_absolute_size(r * 1.3 * Pango.SCALE)
        layout.set_font_description(font)
        # The last character asks for the picture in color.
        layout.set_text(text + "\ufe0f", -1)
        w, h = layout.get_pixel_size()
        cr.move_to(x - w / 2, -h / 2)
        PangoCairo.show_layout(cr, layout)

    def draw_word(self, cr, r, value):
        word, picture = value
        if picture:
            self.draw_emoji(cr, r * 0.8, picture, r * 1.0)
        self.words(cr, word, r * 0.8, -r * 0.75 if picture else 0)

    def draw_text(self, cr, r, text):
        self.words(cr, text, r * (0.5 if len(text) < 7 else 0.36))

    def draw_shape(self, cr, r, name):
        cr.new_path()
        if name in SIDES:
            n = SIDES[name]
            turn = -math.pi / 2 + (math.pi / n if n == 8 else 0)
            for i in range(n):
                t = turn + 2 * math.pi * i / n
                cr.line_to(r * math.cos(t), r * math.sin(t))
        elif name == "circle":
            cr.arc(0, 0, r, 0, 2 * math.pi)
        elif name == "oval":
            cr.save()
            cr.scale(1, 0.6)
            cr.arc(0, 0, r, 0, 2 * math.pi)
            cr.restore()
        elif name == "square":
            cr.rectangle(-r * .8, -r * .8, r * 1.6, r * 1.6)
        elif name == "rectangle":
            cr.rectangle(-r, -r * .55, r * 2, r * 1.1)
        elif name == "diamond":
            for x, y in ((0, -1), (.7, 0), (0, 1), (-.7, 0)):
                cr.line_to(r * x, r * y)
        elif name == "star":
            for i in range(10):
                t = -math.pi / 2 + math.pi * i / 5
                s = r if i % 2 == 0 else r * 0.4
                cr.line_to(s * math.cos(t), s * math.sin(t))
        elif name == "heart":
            cr.move_to(0, r)
            cr.curve_to(-r * 1.6, -r * .1, -r * .7, -r * 1.2, 0, -r * .45)
            cr.curve_to(r * .7, -r * 1.2, r * 1.6, -r * .1, 0, r)
        elif name == "crescent":
            cr.arc(0, 0, r, math.radians(50), math.radians(310))
            t = math.radians(310)
            x, y = r * math.cos(t), r * math.sin(t)
            cr.curve_to(-r * .25, y * .6, -r * .25, -y * .6, x, -y)
        cr.close_path()
        cr.fill()
