#!/usr/bin/env python3
"""Build every AI Safety ANU logo file from the font outlines.

Run from anywhere:  python3 assets/brand/src/build_logo.py

Needs: Python 3 with fontTools and Pillow, and rsvg-convert (librsvg) on PATH.
Writes into the repository: assets/brand/svg, assets/brand/png, assets/favicon.svg,
assets/wordmark.svg, assets/share.png, favicon.ico and apple-touch-icon.png.

All letters are converted to outlines, so the output files need no font.
"""
import math
import os
import re
import subprocess

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.pointInsidePen import PointInsidePen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
BRAND = os.path.join(ROOT, "assets", "brand")

LINE = "#DB7B01"     # the line, and the web address on the banner
GREY = "#767676"     # tagline, on black and on white
BLACK = "#000000"
WHITE = "#FFFFFF"
INK = "#111111"      # letters on white
TAGLINE = "Taking AI risks seriously"
URL = "aisafetyanu.com"

LINE_WEIGHT = 0.103  # of the font size of the letters beside the line
CORNER = 0.334       # corner centreline radius, of that font size


def num(v):
    return ("%.2f" % v).rstrip("0").rstrip(".")


class Face:
    def __init__(self, filename):
        self.font = TTFont(os.path.join(HERE, "fonts", filename))
        self.glyphs = self.font.getGlyphSet()
        self.cmap = self.font.getBestCmap()
        self.upm = self.font["head"].unitsPerEm
        self.cap = self.font["OS/2"].sCapHeight / self.upm

    def advance(self, text, size):
        return sum(self.glyphs[self.cmap[ord(c)]].width for c in text) * size / self.upm

    def text(self, text, size, x, y):
        """Outline `text` with its pen origin at (x, y).

        Returns (path data, ink left, ink right, ink top, ink bottom).
        """
        scale = size / self.upm
        pen = SVGPathPen(self.glyphs, ntos=num)
        left = right = top = bottom = None
        for ch in text:
            name = self.cmap[ord(ch)]
            bounds = BoundsPen(self.glyphs)
            self.glyphs[name].draw(bounds)
            if bounds.bounds:
                x0, y0, x1, y1 = bounds.bounds
                a, b = x + x0 * scale, x + x1 * scale
                t, u = y - y1 * scale, y - y0 * scale
                left = a if left is None else min(left, a)
                right = b if right is None else max(right, b)
                top = t if top is None else min(top, t)
                bottom = u if bottom is None else max(bottom, u)
            self.glyphs[name].draw(TransformPen(pen, (scale, 0, 0, -scale, x, y)))
            x += self.glyphs[name].width * scale
        return pen.getCommands(), left, right, top, bottom

    def ink(self, text, size=1.0):
        return self.text(text, size, 0, 0)[1:]

    def covers(self, ch, size, origin_x, x, y):
        """Is the point (x, y) inside glyph `ch` drawn at (origin_x, 0)?"""
        scale = size / self.upm
        pen = PointInsidePen(self.glyphs, ((x - origin_x) / scale, -y / scale))
        self.glyphs[self.cmap[ord(ch)]].draw(pen)
        return pen.getResult()


BOLD = Face("Poppins-Bold.ttf")
MEDIUM = Face("Poppins-Medium.ttf")


def avatar(letters, ground=None, line=LINE, size=1024, margin=None):
    """Stacked AIS over ANU in a 100 x 100 box.

    margin=None fits the content inside the inscribed circle (for round crops).
    margin=m fits it to the square with m units clear on the tightest side.
    """
    a0, a1, _, _ = BOLD.ink("AIS")
    n0, n1, _, _ = BOLD.ink("ANU")
    anu = 30.0
    # AIS is sized so that AIS + gap + line is exactly as wide as ANU.
    ais = anu * (n1 - n0) / ((a1 - a0) + 2 * LINE_WEIGHT)
    weight = gap = LINE_WEIGHT * ais
    width = anu * (n1 - n0)
    height = BOLD.cap * ais + gap + weight + gap + BOLD.cap * anu
    if margin is None:
        k = 88.0 / math.hypot(width, height)
    else:
        k = (100.0 - 2 * margin) / max(width, height)
    ais, anu, weight, gap, width, height = (v * k for v in (ais, anu, weight, gap, width, height))
    left, top = 50 - width / 2, 50 - height / 2
    base1 = top + BOLD.cap * ais
    line_y = base1 + gap + weight / 2
    base2 = line_y + weight / 2 + gap + BOLD.cap * anu
    d1 = BOLD.text("AIS", ais, left - a0 * ais, base1)[0]
    d2 = BOLD.text("ANU", anu, left - n0 * anu, base2)[0]
    vx = left + width - weight / 2
    r = CORNER * ais
    path = "M%s,%s H%s A%s,%s 0 0 0 %s,%s V%s" % (
        num(left), num(line_y), num(vx - r), num(r), num(r), num(vx), num(line_y - r), num(top))
    rect = '<rect width="100" height="100" fill="%s"/>' % ground if ground else ""
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" width="%d" height="%d" '
        'role="img" aria-label="AIS ANU">%s\n'
        '<path d="%s" fill="%s"/>\n<path d="%s" fill="%s"/>\n'
        '<path d="%s" fill="none" stroke="%s" stroke-width="%s"/>\n</svg>'
        % (size, size, rect, d1, letters, d2, letters, path, line, num(weight)))


def wordmark(letters, grey=GREY, ground=None, line=LINE, url=False, tagline=True, width=2400, pad=6):
    """"AI Safety" underlined by the line, which turns up before "ANU"."""
    size = 100.0
    weight = gap = LINE_WEIGHT * size
    d1, s0, s1, s_top, s_bottom = BOLD.text("AI Safety", size, 0, 0)
    y_top, y_bottom, line_y = gap, gap + weight, gap + weight / 2
    vx = s1 + gap + weight / 2
    r = CORNER * size
    cap_top = -BOLD.cap * size

    # Cut the line where the tail of the y crosses it, 3 units clear either side.
    y_origin = BOLD.advance("AI Safet", size)

    def tail(y):
        xs = [x / 10 for x in range(int(y_origin * 10) - 200, int(s1 * 10) + 50)
              if BOLD.covers("y", size, y_origin, x / 10, y)]
        return min(xs), max(xs)

    (t0, t1), (b0, b1), clear = tail(y_top + 0.01), tail(y_bottom - 0.01), 3.0
    resume = max(t1, b1) + clear + 0.5
    parts = [
        '<path d="M%s,%s H%s L%s,%s H%s Z" fill="%s"/>' % (
            num(s0), num(y_top), num(t0 - clear), num(b0 - clear), num(y_bottom), num(s0), line),
        '<path d="M%s,%s H%s V%s H%s Z" fill="%s"/>' % (
            num(t1 + clear), num(y_top), num(resume + 0.5), num(y_bottom), num(b1 + clear), line),
        '<path d="M%s,%s H%s A%s,%s 0 0 0 %s,%s V%s" fill="none" stroke="%s" stroke-width="%s"/>' % (
            num(resume), num(line_y), num(vx - r), num(r), num(r), num(vx), num(line_y - r),
            num(cap_top), line, num(weight)),
    ]
    anu_left = BOLD.ink("ANU", size)[0]
    d2, q0, q1, _, _ = BOLD.text("ANU", size, vx + weight / 2 + 12 - anu_left, 0)
    parts.append('<path d="%s" fill="%s"/>' % (d1, letters))
    parts.append('<path d="%s" fill="%s"/>' % (d2, letters))
    bottom = max(s_bottom, y_bottom)
    if tagline:
        # The tagline is exactly as wide as "AI Safety".
        g0, g1, g_top, _ = MEDIUM.ink(TAGLINE)
        t_size = (s1 - s0) / (g1 - g0)
        base = s_bottom + 9 - g_top * t_size
        dt, _, _, _, bottom = MEDIUM.text(TAGLINE, t_size, s0 - g0 * t_size, base)
        parts.append('<path d="%s" fill="%s"/>' % (dt, grey))
        if url:
            # The web address is exactly as wide as "ANU".
            u0, u1, _, _ = MEDIUM.ink(URL)
            u_size = (q1 - q0) / (u1 - u0)
            du = MEDIUM.text(URL, u_size, q0 - u0 * u_size, base)[0]
            parts.append('<path d="%s" fill="%s"/>' % (du, line))
    x0, y0 = s0 - pad, min(s_top, cap_top) - pad
    w, h = q1 - s0 + 2 * pad, bottom - y0 + pad
    rect = ('<rect x="%s" y="%s" width="%s" height="%s" fill="%s"/>' % (num(x0), num(y0), num(w), num(h), ground)
            if ground else "")
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="%s %s %s %s" width="%d" height="%d" '
        'role="img" aria-label="AI Safety ANU">%s\n%s\n</svg>'
        % (num(x0), num(y0), num(w), num(h), width, round(width * h / w), rect, "\n".join(parts)))


def framed(inner, frame_w, frame_h, ground, inner_w):
    """Centre a wordmark of width inner_w on a frame_w x frame_h ground."""
    m = re.search(r'viewBox="([^"]+)" width="(\d+)" height="(\d+)"', inner)
    _, _, vw, vh = (float(v) for v in m.group(1).split())
    inner_h = inner_w * vh / vw
    placed = inner.replace(' xmlns="http://www.w3.org/2000/svg"', "").replace(
        'width="%s" height="%s"' % (m.group(2), m.group(3)),
        'x="%.1f" y="%.1f" width="%.1f" height="%.1f"' % (
            (frame_w - inner_w) / 2, (frame_h - inner_h) / 2, inner_w, inner_h), 1)
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d">'
            '<rect width="%d" height="%d" fill="%s"/>\n%s\n</svg>'
            % (frame_w, frame_h, frame_w, frame_h, frame_w, frame_h, ground, placed))


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(text + "\n")


def png(svg_path, png_path, width=None):
    os.makedirs(os.path.dirname(png_path), exist_ok=True)
    cmd = ["rsvg-convert", svg_path, "-o", png_path]
    if width:
        cmd += ["-w", str(width)]
    subprocess.run(cmd, check=True)


def main():
    svg_dir, png_dir = os.path.join(BRAND, "svg"), os.path.join(BRAND, "png")

    def both(name, svg, width=None):
        write(os.path.join(svg_dir, name + ".svg"), svg)
        png(os.path.join(svg_dir, name + ".svg"), os.path.join(png_dir, name + ".png"), width)

    # name suffix, letters, tagline grey, ground, line
    variants = [
        ("black", WHITE, GREY, BLACK, LINE),
        ("white", INK, GREY, WHITE, LINE),
        ("transparent-for-dark-backgrounds", WHITE, GREY, None, LINE),
        ("transparent-for-light-backgrounds", INK, GREY, None, LINE),
        ("transparent-all-white", WHITE, WHITE, None, WHITE),
        ("transparent-all-black", BLACK, BLACK, None, BLACK),
    ]
    for suffix, letters, grey, ground, line in variants:
        both("avatar-" + suffix, avatar(letters, ground, line))
        both("wordmark-" + suffix, wordmark(letters, grey, ground, line, pad=40 if ground else 6))
        if ground is None:
            both("wordmark-no-tagline-" + suffix, wordmark(letters, grey, None, line, tagline=False))

    for name, letters, ground in (("black", WHITE, BLACK), ("white", INK, WHITE)):
        both("lockup-1600x480-" + name, framed(wordmark(letters), 1600, 480, ground, 1200))
        both("banner-1500x500-" + name, framed(wordmark(letters, url=True), 1500, 500, ground, 960))
        # Cover: for profile headers that crop the image and lay an avatar over a corner.
        # The wordmark stays inside the middle 46% of the width and 34% of the height.
        both("cover-2400x800-" + name, framed(wordmark(letters), 2400, 800, ground, 1100))

    # Favicon: same mark, fitted to the square instead of the circle.
    favicon = avatar(WHITE, BLACK, margin=7)
    write(os.path.join(svg_dir, "favicon.svg"), favicon)
    write(os.path.join(ROOT, "assets", "favicon.svg"), favicon)
    for size in (16, 32, 48, 180, 192, 512):
        png(os.path.join(svg_dir, "favicon.svg"), os.path.join(png_dir, "favicon-%d.png" % size), size)
    icons = [Image.open(os.path.join(png_dir, "favicon-%d.png" % s)).convert("RGBA") for s in (48, 32, 16)]
    icons[0].save(os.path.join(ROOT, "favicon.ico"), format="ICO", sizes=[(48, 48), (32, 32), (16, 16)],
                  append_images=icons[1:])
    Image.open(os.path.join(png_dir, "favicon-180.png")).convert("RGB").save(
        os.path.join(ROOT, "apple-touch-icon.png"))

    # Files the site itself uses.
    write(os.path.join(ROOT, "assets", "wordmark.svg"), wordmark(WHITE))
    share = os.path.join(BRAND, "share.svg")
    write(share, framed(wordmark(WHITE), 1200, 630, BLACK, 890))
    png(share, os.path.join(ROOT, "assets", "share.png"))
    os.remove(share)


if __name__ == "__main__":
    main()
