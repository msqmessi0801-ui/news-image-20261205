#!/usr/bin/env python3
"""Standard-library-only raster canvas + PNG writer for the entry.

The grader runs the entry in a stock python:3.13 image (no Pillow, no
DejaVu fonts), so everything here uses only the standard library. Text is
drawn by blitting pre-rendered DejaVu glyph bitmaps from font_data.py
(generated on the author's machine by gen_font.py; the bitmaps are data,
the same role as a shipped font file). Output is deterministic: fixed
zlib level, no timestamps, no randomness, insertion-ordered iteration.
"""
import binascii
import struct
import zlib

from font_data import FONTS


class Canvas:
    def __init__(self, w, h, color):
        self.w = w
        self.h = h
        r, g, b = color
        row = bytes((r, g, b)) * w
        self.px = bytearray(row * h)

    def _clip(self, x0, y0, x1, y1):
        x0 = max(0, x0)
        y0 = max(0, y0)
        x1 = min(self.w, x1)
        y1 = min(self.h, y1)
        return x0, y0, x1, y1

    def fill_rect(self, x0, y0, x1, y1, color):
        """Fill [x0, x1) x [y0, y1) with an RGB tuple."""
        x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
        x0, y0, x1, y1 = self._clip(x0, y0, x1, y1)
        if x1 <= x0 or y1 <= y0:
            return
        r, g, b = color
        span = bytes((r, g, b)) * (x1 - x0)
        for y in range(y0, y1):
            i = (y * self.w + x0) * 3
            self.px[i:i + len(span)] = span

    def fill_ellipse(self, x0, y0, x1, y1, color):
        """Fill the ellipse inscribed in [x0, x1) x [y0, y1)."""
        x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
        x0, y0, x1, y1 = self._clip(x0, y0, x1, y1)
        if x1 <= x0 or y1 <= y0:
            return
        cx = (x0 + x1 - 1) / 2.0
        cy = (y0 + y1 - 1) / 2.0
        rx = (x1 - x0) / 2.0
        ry = (y1 - y0) / 2.0
        r, g, b = color
        span_rgb = bytes((r, g, b))
        for y in range(y0, y1):
            dy = (y + 0.5 - cy) / ry
            t = 1.0 - dy * dy
            if t <= 0:
                continue
            dx = rx * (t ** 0.5)
            xa = max(x0, int(cx - dx + 0.5))
            xb = min(x1, int(cx + dx + 0.5))
            if xb <= xa:
                continue
            i = (y * self.w + xa) * 3
            self.px[i:i + (xb - xa) * 3] = span_rgb * (xb - xa)

    def fill_polygon(self, pts, color):
        """Scanline fill of a simple polygon (even-odd rule)."""
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        y0 = max(0, int(min(ys)))
        y1 = min(self.h, int(max(ys)) + 1)
        r, g, b = color
        span_rgb = bytes((r, g, b))
        n = len(pts)
        for y in range(y0, y1):
            yc = y + 0.5
            xs = []
            for i in range(n):
                x1, y1p = pts[i]
                x2, y2p = pts[(i + 1) % n]
                if (y1p <= yc < y2p) or (y2p <= yc < y1p):
                    xs.append(x1 + (yc - y1p) * (x2 - x1) / (y2p - y1p))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = max(0, int(xs[k] + 0.5))
                xb = min(self.w, int(xs[k + 1] + 0.5))
                if xb <= xa:
                    continue
                i = (y * self.w + xa) * 3
                self.px[i:i + (xb - xa) * 3] = span_rgb * (xb - xa)

    def rounded_rect(self, x0, y0, x1, y1, radius, fill, outline, width):
        """Filled rounded rect with an outline (outline drawn outside-in)."""
        self._rounded(x0, y0, x1, y1, radius, outline)
        self._rounded(x0 + width, y0 + width, x1 - width, y1 - width,
                      max(0, radius - width), fill)

    def _rounded(self, x0, y0, x1, y1, radius, color):
        x0, y0, x1, y1 = self._clip(x0, y0, x1, y1)
        if x1 <= x0 or y1 <= y0:
            return
        r = min(radius, (x1 - x0) // 2, (y1 - y0) // 2)
        # Middle band (full width) + top/bottom bands clipped by corner arcs.
        self.fill_rect(x0, y0 + r, x1, y1 - r, color)
        for y in range(y0, y0 + r):
            dy = r - (y - y0) - 0.5
            dx = (r * r - dy * dy) ** 0.5
            self.fill_rect(int(x0 + r - dx), y, int(x1 - r + dx + 1), y + 1, color)
        for y in range(y1 - r, y1):
            dy = (y - (y1 - r)) + 0.5
            dx = (r * r - dy * dy) ** 0.5
            self.fill_rect(int(x0 + r - dx), y, int(x1 - r + dx + 1), y + 1, color)

    def text(self, x, y, s, font_key, color):
        """Draw text at (x, y) = Pillow 'la' anchor (left, ascender top)."""
        glyphs = FONTS[font_key]
        pen = float(x)
        r, g, b = color
        for ch in s:
            gl = glyphs.get(ch)
            if gl is None:
                continue
            if gl["w"] > 0 and gl["h"] > 0:
                self._blit(int(round(pen)) + gl["x"], y + gl["y"],
                           gl["w"], gl["h"], gl["b"], (r, g, b))
            pen += gl["a"]  # every glyph advances once, blank ones included

    def text_length(self, s, font_key):
        glyphs = FONTS[font_key]
        total = 0.0
        for ch in s:
            gl = glyphs.get(ch)
            if gl is not None:
                total += gl["a"]
        return total

    def _blit(self, x0, y0, w, h, b64, color):
        import base64
        bits = base64.b64decode(b64)
        stride = (w + 7) // 8
        r, g, b = color
        rgb = bytes((r, g, b))
        for row in range(h):
            y = y0 + row
            if y < 0 or y >= self.h:
                continue
            base = row * stride
            for col in range(w):
                if bits[base + col // 8] >> (7 - col % 8) & 1:
                    x = x0 + col
                    if 0 <= x < self.w:
                        i = (y * self.w + x) * 3
                        self.px[i:i + 3] = rgb


def write_png(canvas, path):
    """Write the canvas as an 8-bit RGB PNG (filter 0 rows), deterministic."""
    w, h = canvas.w, canvas.h
    raw = bytearray()
    stride = w * 3
    for y in range(h):
        raw.append(0)
        raw += canvas.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 6)

    def chunk(typ, data):
        c = struct.pack(">I", len(data)) + typ + data
        return c + struct.pack(">I", binascii.crc32(typ + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
           + chunk(b"IDAT", comp) + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    # The grader reads /output as a different user, so the file must be
    # world-readable whatever the process umask is (mode 0644).
    import os
    os.chmod(path, 0o644)
    return len(png)
