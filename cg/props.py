"""Scenery and effects, all built from the hand-written primitives."""
import math
import random

from .canvas import WIDTH, HEIGHT
from .transform import Matrix

WHITE = (255, 255, 255)
YELLOW = (255, 230, 80)
PINK = (255, 120, 170)
RED = (230, 50, 70)
GREEN = (90, 200, 110)
BLUE = (110, 170, 255)
GREY = (150, 150, 160)
VIOLET = (200, 120, 255)


# The heart outline in its own model space (roughly -1..1), computed once.
_HEART = [(16 * math.sin(a) ** 3 / 17,
           -(13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 17)
          for a in (2 * math.pi * i / 40 for i in range(40))]


def heart(canvas, x, y, size=8, color=RED, filled=True, angle=0):
    """Parametric heart curve, placed with scale -> rotate -> translate."""
    m = Matrix.translate(x, y) @ Matrix.rotate(angle) @ Matrix.scale(size)
    pts = m.apply_all(_HEART)
    canvas.set_color(color)
    if filled:
        canvas.fill_polygon(pts)
    canvas.polygon(pts)


def broken_heart(canvas, x, y, size=8, color=RED, gap=0.0):
    """Heart split by a zig-zag crack; `gap` slides the halves apart."""
    canvas.set_color(color)
    crack = [(0, -0.45), (0.2, -0.1), (-0.15, 0.2), (0.1, 0.5), (0, 0.95)]
    left = [p for p in _HEART if p[0] <= 0]
    right = [p for p in _HEART if p[0] >= 0]
    for half, side in ((right, 1), (left, -1)):
        m = (Matrix.translate(x + side * gap, y) @ Matrix.rotate(side * gap * 2)
             @ Matrix.scale(size))
        ordered = half + crack[::-1] if side == 1 else crack + half
        canvas.fill_polygon(m.apply_all(ordered))


def ground(canvas, y=220, color=VIOLET):
    canvas.set_color(color)
    canvas.line(0, y, WIDTH - 1, y)


def sun(canvas, x, y, r=16, t=0.0, color=YELLOW):
    canvas.set_color(color)
    canvas.fill_circle(x, y, r)
    spin = Matrix.rotate_about(t * 20, x, y)          # rays rotate about the centre
    for i in range(12):
        a = math.radians(i * 30)
        p1 = spin.apply(x + math.cos(a) * (r + 4), y + math.sin(a) * (r + 4))
        p2 = spin.apply(x + math.cos(a) * (r + 10), y + math.sin(a) * (r + 10))
        canvas.line(*p1, *p2)


def moon(canvas, x, y, r=14, color=(240, 240, 210), sky=(0, 0, 0)):
    canvas.set_color(color)
    canvas.fill_circle(x, y, r)
    canvas.set_color(sky)                              # bite out a crescent
    canvas.fill_circle(x + r * 0.45, y - r * 0.2, r * 0.85)


def cloud(canvas, x, y, size=1.0, color=WHITE):
    canvas.set_color(color)
    for dx, dy, r in ((-14, 3, 9), (-3, -4, 12), (10, 0, 10), (20, 5, 7), (2, 6, 9)):
        canvas.fill_circle(x + dx * size, y + dy * size, r * size)


def flower(canvas, x, y, size=1.0, petal=PINK, angle=0):
    """Flower held at (x, y) - the bottom of its stem."""
    m = Matrix.translate(x, y) @ Matrix.rotate(angle) @ Matrix.scale(size)
    canvas.set_color(GREEN)
    canvas.line(*m.apply(0, 0), *m.apply(0, -12))
    canvas.line(*m.apply(0, -5), *m.apply(4, -8))
    canvas.set_color(petal)
    for i in range(5):
        a = math.radians(i * 72)
        canvas.fill_circle(*m.apply(math.cos(a) * 3, -14 + math.sin(a) * 3), 2 * size)
    canvas.set_color(YELLOW)
    canvas.fill_circle(*m.apply(0, -14), 1.5 * size)


def tree(canvas, x, y, size=1.0, sway=0.0):
    m = Matrix.translate(x, y) @ Matrix.shear(sway) @ Matrix.scale(size)
    canvas.set_color((150, 100, 60))
    canvas.fill_polygon(m.apply_all([(-3, 0), (3, 0), (2, -30), (-2, -30)]))
    canvas.set_color(GREEN)
    for dx, dy, r in ((0, -44, 14), (-11, -34, 10), (11, -34, 10)):
        canvas.fill_circle(*m.apply(dx, dy), r * size)


def bench(canvas, x, y, color=(170, 120, 70)):
    canvas.set_color(color)
    canvas.fill_rect(x - 24, y - 13, 48, 3)
    canvas.line(x - 24, y - 26, x + 24, y - 26)
    canvas.line(x - 24, y - 21, x + 24, y - 21)
    for lx in (-20, 20):
        canvas.line(x + lx, y - 26, x + lx, y)


def house(canvas, x, y, color=GREY):
    canvas.set_color(color)
    canvas.rect(x - 22, y - 28, 44, 28)
    canvas.polygon([(x - 27, y - 28), (x, y - 48), (x + 27, y - 28)])
    canvas.rect(x - 5, y - 16, 10, 16)
    canvas.rect(x + 9, y - 22, 8, 8)


def speech_bubble(canvas, text, x, y, color=YELLOW, size=9, thought=False, fill=(0, 0, 0)):
    """Bubble whose tail points down at (x, y). `text` may contain newlines."""
    lines = text.split("\n")
    sizes = [canvas.text_size(line, size) for line in lines]
    w = max(s[0] for s in sizes) + 12
    line_h = sizes[0][1]
    h = line_h * len(lines) + 8
    left = max(4, min(WIDTH - w - 4, x - w / 2))
    top = y - 10 - h
    canvas.set_color(fill)
    canvas.fill_rect(left, top, w, h)
    canvas.set_color(color)
    canvas.rect(left, top, w, h)
    if thought:
        canvas.circle(x, y - 6, 2)
        canvas.circle(x - 2, y - 1, 1)
    else:
        canvas.polyline([(x - 4, top + h), (x, y - 2), (x + 4, top + h)])
    for i, line in enumerate(lines):
        canvas.text(line, left + w / 2, top + 4 + line_h * (i + 0.5), size, color)


def stars(canvas, t=0.0, count=40, seed=7, max_y=150):
    rng = random.Random(seed)
    for _ in range(count):
        x, y = rng.randrange(WIDTH), rng.randrange(max_y)
        twinkle = 0.5 + 0.5 * math.sin(t * rng.uniform(1, 4) + rng.uniform(0, 6))
        v = int(90 + 165 * twinkle)
        canvas.set_color((v, v, v))
        canvas.plot(x, y)


class Rain:
    """Particle system: short slanted streaks falling from a region."""

    def __init__(self, x1=0, x2=WIDTH, top=0, bottom=220, count=60, seed=1):
        self.rng = random.Random(seed)
        self.x1, self.x2, self.top, self.bottom = x1, x2, top, bottom
        self.drops = [[self.rng.uniform(x1, x2), self.rng.uniform(top, bottom),
                       self.rng.uniform(140, 220)] for _ in range(count)]

    def move(self, dx):
        self.x1 += dx
        self.x2 += dx
        for d in self.drops:
            d[0] += dx

    def update(self, dt):
        for d in self.drops:
            d[1] += d[2] * dt
            if d[1] > self.bottom:
                d[0] = self.rng.uniform(self.x1, self.x2)
                d[1] = self.top

    def draw(self, canvas, color=BLUE):
        canvas.set_color(color)
        for x, y, _ in self.drops:
            canvas.line(x, y, x - 1, y + 4)


class FloatingHearts:
    """Particle system: hearts drift up from a point, wobbling and shrinking."""

    def __init__(self, seed=3):
        self.rng = random.Random(seed)
        self.items = []
        self._timer = 0.0

    def update(self, dt, x=None, y=None, rate=6):
        if x is not None:
            self._timer += dt
            while self._timer > 1 / rate:
                self._timer -= 1 / rate
                self.items.append([x + self.rng.uniform(-10, 10), y, 0.0,
                                   self.rng.uniform(0, 6), self.rng.uniform(3, 6)])
        for h in self.items:
            h[1] -= 28 * dt
            h[2] += dt
        self.items = [h for h in self.items if h[2] < 2.5]

    def draw(self, canvas, color=RED):
        for x, y, age, phase, size in self.items:
            wobble = math.sin(age * 4 + phase)
            heart(canvas, x + wobble * 5, y, size * (1 - age / 3), color, angle=wobble * 15)


# --- props added for the university story -----------------------------------
def mix(c1, c2, k):
    """Blend two colours (k = 0 gives c1, k = 1 gives c2)."""
    k = max(0.0, min(1.0, k))
    return tuple(int(a + (b - a) * k) for a, b in zip(c1, c2))


def bird(canvas, x, y, t, size=1.0, color=(40, 40, 60), phase=0.0):
    """A flying bird: two wings whose tips flap up and down on a sine wave."""
    flap = math.sin(t * 10 + phase) * 4 * size
    canvas.set_color(color)
    canvas.polyline([(x - 7 * size, y - flap), (x - 3 * size, y - 1 - flap * 0.3), (x, y),
                     (x + 3 * size, y - 1 - flap * 0.3), (x + 7 * size, y - flap)])


def flock(canvas, t, count=5, y=55, speed=45, color=(40, 40, 60)):
    """Birds in a V formation crossing the sky from left to right, looping."""
    lead = (t * speed) % (WIDTH + 160) - 40
    for i in range(count):
        rank = (i + 1) // 2                       # 0, 1, 1, 2, 2 ...
        side = 1 if i % 2 else -1
        bird(canvas, lead - rank * 16, y + side * rank * 9 + 4 * math.sin(t * 1.5 + i),
             t, 0.9, color, phase=i * 1.3)


# Building sizes are matched to the ADULT stick figure (~45 px, about 1.7 m), so
# 1 px is roughly 4 cm: doors are ~52 px (2.1 m), a storey is ~60-70 px.
HOME_DOOR = 22          # x offset of the home's door centre from the house centre


def _window(canvas, x, y, w, h, frame=(90, 60, 40), glass=(150, 205, 240)):
    canvas.set_color(glass)
    canvas.fill_rect(x, y, w, h)
    canvas.set_color(frame)
    canvas.rect(x, y, w, h)
    canvas.line(x + w / 2, y, x + w / 2, y + h)
    canvas.line(x, y + h / 2, x + w, y + h / 2)


def home(canvas, x, y):
    """A family house centred at x. Its door is centred at x + HOME_DOOR."""
    canvas.set_color((150, 90, 70))
    canvas.fill_rect(x + 22, y - 104, 12, 30)                         # chimney
    canvas.set_color((240, 220, 180))
    canvas.fill_rect(x - 55, y - 64, 110, 64)                         # walls
    canvas.set_color((200, 70, 60))
    canvas.fill_polygon([(x - 64, y - 64), (x, y - 100), (x + 64, y - 64)])
    canvas.set_color((160, 50, 45))
    canvas.line(x - 64, y - 64, x + 64, y - 64)                       # eaves
    _window(canvas, x - 44, y - 50, 26, 22)
    _window(canvas, x - 9, y - 87, 18, 14)                            # attic window
    door = x + HOME_DOOR
    canvas.set_color((120, 75, 45))
    canvas.fill_rect(door - 11, y - 52, 22, 52)
    canvas.set_color((90, 55, 35))
    canvas.rect(door - 11, y - 52, 22, 52)
    canvas.set_color(YELLOW)
    canvas.fill_circle(door + 6, y - 26, 1)                           # handle
    canvas.set_color((170, 160, 150))
    canvas.fill_rect(door - 15, y - 2, 30, 3)                         # step


def university(canvas, x, y):
    """Two-storey university building with columns and a pediment.
    The double door is centred at x."""
    """WALL COLOUR CHANGE"""
    wall, sign = (225, 205, 170), (185, 110, 85)
    canvas.set_color(wall)
    canvas.fill_rect(x - 110, y - 140, 220, 140)
    canvas.set_color(sign)
    canvas.fill_polygon([(x - 120, y - 140), (x, y - 172), (x + 120, y - 140)])
    canvas.set_color((205, 185, 150))
    canvas.fill_rect(x - 120, y - 144, 240, 5)                        # cornice
    canvas.fill_rect(x - 110, y - 74, 220, 3)                         # floor band
    for wx in (-92, -60, 46, 78):                                     # two rows of windows
        _window(canvas, x + wx, y - 124, 14, 26)
        _window(canvas, x + wx, y - 58, 14, 26)
    _window(canvas, x - 7, y - 124, 14, 26)                           # above the door
    canvas.set_color((250, 250, 245))
    for cx in (-72, -40, 34, 66):                                     # columns
        canvas.fill_rect(x + cx, y - 140, 6, 140)
    canvas.set_color((110, 70, 45))
    canvas.fill_rect(x - 16, y - 56, 32, 56)                          # double door
    canvas.set_color((70, 45, 30))
    canvas.rect(x - 16, y - 56, 32, 56)
    canvas.line(x, y - 56, x, y)
    canvas.set_color(YELLOW)
    canvas.fill_circle(x - 3, y - 28, 1)
    canvas.fill_circle(x + 3, y - 28, 1)
    canvas.set_color((170, 160, 150))
    canvas.fill_rect(x - 30, y - 3, 60, 3)                            # steps
    canvas.fill_rect(x - 24, y - 6, 48, 3)
    canvas.text("UNIVERSITY", x, y - 154, 7, (255, 255, 255))


def bouquet(canvas, x, y, angle=0, size=1.0):
    """Three flowers held together at (x, y)."""
    for a, color in ((-22, RED), (22, YELLOW), (0, PINK)):
        flower(canvas, x, y, size, color, angle + a)


def chair_and_desk(canvas, x, y, facing=-1, color=(120, 80, 50), scale=1.0):
    """Classroom seat for a figure sitting at x and facing `facing`.
    `scale` should match the seated figure's scale."""
    f, s = facing, scale
    canvas.set_color(color)
    canvas.line(x - 5 * f * s, y - 13 * s, x + 7 * f * s, y - 13 * s)        # seat
    canvas.line(x - 5 * f * s, y - 13 * s, x - 5 * f * s, y - 32 * s)        # back rest
    canvas.line(x - 5 * f * s, y - 13 * s, x - 5 * f * s, y)
    canvas.line(x + 6 * f * s, y - 13 * s, x + 6 * f * s, y)
    left = min(x + 10 * f * s, x + 34 * f * s)
    canvas.fill_rect(left, y - 26 * s, 24 * s, max(2, 3 * s))               # desk top
    canvas.line(x + 22 * f * s, y - 23 * s, x + 22 * f * s, y)


def wheel(canvas, x, y, angle, r=7):
    canvas.set_color((30, 30, 35))
    canvas.fill_circle(x, y, r)
    canvas.set_color((190, 190, 200))
    canvas.fill_circle(x, y, r * 0.4)
    spin = Matrix.rotate_about(angle, x, y)                         # spokes rotate
    for a in (0, 90):
        p1 = spin.apply(x + math.cos(math.radians(a)) * (r - 1), y + math.sin(math.radians(a)) * (r - 1))
        p2 = spin.apply(x - math.cos(math.radians(a)) * (r - 1), y - math.sin(math.radians(a)) * (r - 1))
        canvas.line(*p1, *p2)


class Car:
    """A car modelled around (0, 0) = the ground under its centre, facing +x.

    The model is 72 x 33 units; `size` scales it to the scene (stretched a little
    lengthwise), so at the default it is ~104 px long and ~41 px tall - just under
    the height of an ADULT figure and over twice as long.

    `broken` (0..1) drops the front, pops the bonnet and lets the front wheel
    roll away by `loose` pixels.
    """
    WHEEL_R = 7
    STRETCH = 1.15
    """Change the car colour"""
    def __init__(self, x, y, color=RED, facing=1, size=1.25):
        self.x, self.y, self.color, self.facing = x, y, color, facing
        self.size = size
        self.wheel_angle = 0.0
        self.occupied = False
        self.broken = 0.0
        self.loose = 0.0
        self.shake = 0.0

    @property
    def wheel_r(self):
        return self.WHEEL_R * self.size

    def point(self, mx, my):
        """Screen position of a point given in the car's model units (handy for
        placing smoke, text, etc.). Ignores the facing flip."""
        return (self.x + mx * self.size * self.STRETCH, self.y + my * self.size)

    def drive(self, dx):
        """Move, and roll the wheels by the matching angle (arc = r * angle)."""
        self.x += dx
        self.wheel_angle += math.degrees(dx / self.wheel_r) * self.facing

    def draw(self, canvas):
        sx, sy = self.size * self.STRETCH, self.size
        # Snap the whole car to a whole pixel, so the body and wheels always move
        # together. Rounding each part separately made the wheels wobble against
        # the body by a pixel while it was driving.
        base = Matrix.translate(round(self.x + self.shake), self.y) @ Matrix.scale(sx, sy)
        if self.facing < 0:
            base = base @ Matrix.reflect_x()
        # When broken the body tips forward about the rear wheel.
        body = base @ Matrix.rotate_about(5 * self.broken, -20, 0)

        canvas.set_color(self.color)
        canvas.fill_polygon(body.apply_all([(-36, -20), (30, -20), (36, -16), (36, -7), (-36, -7)]))
        canvas.fill_polygon(body.apply_all([(-22, -20), (-14, -33), (10, -33), (20, -20)]))
        canvas.set_color((205, 232, 250))
        canvas.fill_polygon(body.apply_all([(-18, -21), (-12, -31), (8, -31), (16, -21)]))
        canvas.set_color(self.color)
        canvas.line(*body.apply(-2, -31), *body.apply(-2, -21))
        if self.occupied:
            canvas.set_color((20, 40, 140))
            canvas.fill_circle(*body.apply(5, -25), 3 * sy)
        canvas.set_color(YELLOW)
        canvas.fill_circle(*body.apply(34, -14), 2 * sy)
        if self.broken > 0:                                         # bonnet swings up
            hinge = body @ Matrix.rotate_about(-65 * self.broken, 18, -20)
            canvas.set_color(mix(self.color, (0, 0, 0), 0.3))
            canvas.fill_polygon(hinge.apply_all([(18, -21), (34, -20), (34, -18), (18, -19)]))

        r = self.wheel_r
        wheel(canvas, *body.apply(-20, -7), self.wheel_angle, r)
        roll = math.degrees(self.loose / r)
        # `loose` is in screen pixels; divide by the x scale to move in model units.
        front = base.apply(20 + self.loose / sx, -7) if self.broken > 0 else body.apply(20, -7)
        wheel(canvas, front[0], front[1], self.wheel_angle + roll * self.facing, r)


class Smoke:
    """Particle system: grey puffs that rise, drift and grow."""

    def __init__(self, seed=5):
        self.rng = random.Random(seed)
        self.items = []
        self._timer = 0.0

    def update(self, dt, x=None, y=None, rate=9):
        if x is not None:
            self._timer += dt
            while self._timer > 1 / rate:
                self._timer -= 1 / rate
                self.items.append([x + self.rng.uniform(-3, 3), y, 0.0, self.rng.uniform(-8, 8)])
        for s in self.items:
            s[0] += s[3] * dt
            s[1] -= 22 * dt
            s[2] += dt
        self.items = [s for s in self.items if s[2] < 2.2]

    def draw(self, canvas):
        for x, y, age, _ in self.items:
            v = int(70 + 60 * age)
            canvas.set_color((v, v, v))
            canvas.fill_circle(x, y, 2 + age * 4)
