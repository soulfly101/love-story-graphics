"""The drawing surface. Everything on screen goes through these methods.

The scene is drawn on a small logical canvas (480 x 270) which is scaled up
3x/2x to the window, so the hand-plotted pixels are clearly visible. Text is
the only thing drawn by pygame itself (font rasterisation is out of scope);
it is queued and drawn after the scale-up so it stays sharp.
"""
import math

import pygame

from . import algorithms as alg
from .transform import Matrix

WIDTH, HEIGHT = 480, 270


class Canvas:
    def __init__(self, scale=2):
        self.scale = scale
        self.surface = pygame.Surface((WIDTH, HEIGHT), 0, 32)
        self.color = (255, 255, 255)
        self.thickness = 1
        self._texts = []
        self._fonts = {}
        self._frame = None               # full-size frame, built in present()
        self._veil = None
        self.pixels_plotted = 0          # handy statistic for the demo/report

    # --- state -------------------------------------------------------------
    def clear(self, color=(0, 0, 0)):
        self.surface.fill(color)
        self._texts = []
        self.pixels_plotted = 0

    def set_color(self, color):
        self.color = color

    def set_thickness(self, t):
        self.thickness = max(1, int(t))

    # --- the two low-level writes -------------------------------------------
    def plot(self, x, y):
        """Write one pixel (or a t x t block when thickness > 1)."""
        t = self.thickness
        if t == 1:
            if 0 <= x < WIDTH and 0 <= y < HEIGHT:
                self.surface.set_at((x, y), self.color)
        else:
            x0, y0 = x - t // 2, y - t // 2
            x1, y1 = max(0, x0), max(0, y0)
            x2, y2 = min(WIDTH, x0 + t), min(HEIGHT, y0 + t)
            if x2 > x1 and y2 > y1:
                self.surface.fill(self.color, (x1, y1, x2 - x1, y2 - y1))
        self.pixels_plotted += 1

    def span(self, x1, x2, y):
        """Write a horizontal run of pixels on one scan line (used by fills)."""
        self._fast_span()(x1, x2, y)

    # --- outlines -----------------------------------------------------------
    def line(self, x1, y1, x2, y2):
        if self.thickness != 1:
            alg.bresenham_line(x1, y1, x2, y2, self.plot)
            return
        # Fast path for 1-pixel lines (most outlines): a local plot callback that
        # skips the thickness check and attribute lookups on every pixel.
        set_at, color = self.surface.set_at, self.color

        def plot(x, y):
            if 0 <= x < WIDTH and 0 <= y < HEIGHT:
                set_at((x, y), color)

        alg.bresenham_line(x1, y1, x2, y2, plot)
        self.pixels_plotted += max(abs(round(x2) - round(x1)), abs(round(y2) - round(y1))) + 1

    def dda_line(self, x1, y1, x2, y2):
        alg.dda_line(x1, y1, x2, y2, self.plot)

    def circle(self, cx, cy, r):
        alg.midpoint_circle(cx, cy, r, self.plot)

    def ellipse(self, cx, cy, rx, ry):
        alg.midpoint_ellipse(cx, cy, rx, ry, self.plot)

    def polyline(self, points, closed=False):
        for i in range(len(points) - 1):
            self.line(points[i][0], points[i][1], points[i + 1][0], points[i + 1][1])
        if closed and len(points) > 2:
            self.line(points[-1][0], points[-1][1], points[0][0], points[0][1])

    def polygon(self, points):
        self.polyline(points, closed=True)

    def rect(self, x, y, w, h):
        self.polygon([(x, y), (x + w, y), (x + w, y + h), (x, y + h)])

    def bezier(self, p0, p1, p2, p3, segments=16):
        self.polyline(alg.bezier_points(p0, p1, p2, p3, segments))

    # --- fills --------------------------------------------------------------
    def _fast_span(self):
        """A span callback bound to the current colour: the fill algorithms call it
        once per scan line, so it skips the method lookup of span().

        The span is clipped to the canvas here. pygame does not clip a fill that
        starts left of (or above) the surface - it moves it to start at 0 - so a
        shape entering from the left edge (the car, a cloud) was drawn squashed."""
        fill, color = self.surface.fill, self.color

        def span(x1, x2, y):
            if not 0 <= y < HEIGHT:
                return
            if x2 < x1:
                x1, x2 = x2, x1
            if x1 < 0:
                x1 = 0
            if x2 >= WIDTH:
                x2 = WIDTH - 1
            if x2 < x1:
                return                     # entirely off the canvas
            fill(color, (x1, y, x2 - x1 + 1, 1))
            self.pixels_plotted += x2 - x1 + 1

        return span

    def fill_circle(self, cx, cy, r):
        alg.fill_circle(cx, cy, r, self._fast_span())

    def fill_polygon(self, points):
        alg.scanline_fill(points, self._fast_span())

    def fill_rect(self, x, y, w, h):
        self.fill_polygon([(x, y), (x + w, y), (x + w, y + h), (x, y + h)])

    def fill_ellipse(self, cx, cy, rx, ry, steps=40):
        """Ellipse filled as a polygon (unit circle scaled by a matrix)."""
        unit = [(math.cos(2 * math.pi * i / steps), math.sin(2 * math.pi * i / steps))
                for i in range(steps)]
        m = Matrix.translate(cx, cy) @ Matrix.scale(rx, ry)
        self.fill_polygon(m.apply_all(unit))

    # --- text (drawn by pygame, after scaling) --------------------------------
    def text(self, string, x, y, size=10, color=None, center=True):
        self._texts.append((string, x, y, size, color or self.color, center))

    def text_size(self, string, size=10):
        """Size of a string in logical canvas units."""
        w, h = self._font(size).size(string)
        return w / self.scale, h / self.scale

    def _font(self, size):
        key = int(size * self.scale)
        if key not in self._fonts:
            self._fonts[key] = pygame.font.SysFont("georgia,timesnewroman,times", key)
        return self._fonts[key]

    # --- output -------------------------------------------------------------
    def present(self, window, fade=0.0):
        """Scale the logical canvas up, draw the queued text, then copy the
        finished frame to the window. `fade` (0..1) darkens the frame for
        scene transitions.

        The frame is composed on an ordinary opaque surface first. On macOS the
        window surface carries an alpha channel, and drawing text straight onto
        it left the text see-through on screen.
        """
        size = window.get_size()
        if self._frame is None or self._frame.get_size() != size:
            self._frame = pygame.Surface(size, 0, 32)       # opaque, same format as the canvas
            self._veil = pygame.Surface(size, 0, 32)
        frame = self._frame
        pygame.transform.scale(self.surface, size, frame)
        s = self.scale
        for string, x, y, size_, color, center in self._texts:
            img = self._font(size_).render(string, True, color)
            if center:
                pos = (int(x * s - img.get_width() / 2), int(y * s - img.get_height() / 2))
            else:
                pos = (int(x * s), int(y * s))
            frame.blit(img, pos)
        if fade > 0:
            self._veil.set_alpha(int(255 * min(1.0, fade)))
            frame.blit(self._veil, (0, 0))
        window.blit(frame, (0, 0))
