"""Love Story - engine demo.

Run with:   .venv/bin/python demo.py

This plays a short ENGINE DEMO that shows every building block (algorithms,
transformations, the stick figure, props, particles). The story itself is in
main.py.
"""
import math

from cg import props, stickman as sm
from cg.canvas import WIDTH
from cg.scene import Scene, TitleCard, Player, progress, ease, lerp
from cg.stickman import Stickman
from cg.transform import Matrix

GROUND = 220


class PrimitivesDemo(Scene):
    """The raw algorithms: lines, circles, ellipses, fills, transformations."""
    duration = 7.0

    def draw(self, canvas, t):
        canvas.text("Bresenham / DDA lines", 80, 20, 7, props.GREY)
        canvas.set_color(props.YELLOW)
        for i in range(12):                       # a fan of lines in every octant
            a = math.radians(i * 30 + t * 20)
            canvas.line(80, 75, 80 + math.cos(a) * 40, 75 + math.sin(a) * 40)

        canvas.text("Midpoint circle / ellipse", 240, 20, 7, props.GREY)
        canvas.set_color(props.BLUE)
        for r in (10, 22, 34):
            canvas.circle(240, 75, r + 3 * math.sin(t * 2 + r))
        canvas.set_color(props.PINK)
        canvas.ellipse(240, 75, 44, 14)

        canvas.text("Scan-line fill", 400, 20, 7, props.GREY)
        star = [(math.cos(math.radians(i * 36 - 90)) * (38 if i % 2 == 0 else 15),
                 math.sin(math.radians(i * 36 - 90)) * (38 if i % 2 == 0 else 15))
                for i in range(10)]
        canvas.set_color(props.VIOLET)
        canvas.fill_polygon(Matrix.translate(400, 78).apply_all(star))

        canvas.text("Translate, rotate, scale, shear, reflect", 240, 140, 7, props.GREY)
        square = [(-14, -14), (14, -14), (14, 14), (-14, 14)]
        k = ease(progress(t % 3.5, 0.3, 2.5))
        demos = [
            (Matrix.translate(60 + 30 * k, 200), props.GREEN),
            (Matrix.translate(160, 200) @ Matrix.rotate(180 * k), props.YELLOW),
            (Matrix.translate(240, 200) @ Matrix.scale(1 + 0.8 * k, 1 - 0.4 * k), props.BLUE),
            (Matrix.translate(320, 200) @ Matrix.shear(0.8 * k), props.PINK),
            (Matrix.translate(410, 200) @ Matrix.scale(lerp(1, -1, k), 1), props.RED),
        ]
        for m, color in demos:
            canvas.set_color(color)
            pts = m.apply_all(square)
            canvas.polygon(pts)
            canvas.line(*pts[0], *pts[2])         # diagonal, to show orientation


class MeetDemo(Scene):
    """Two figures walk in, wave, and one offers a flower."""
    duration = 10.0

    def start(self):
        self.a = Stickman(-20, GROUND, props.YELLOW, facing=1)
        self.b = Stickman(WIDTH + 20, GROUND, props.WHITE, facing=-1, hair=True)
        self.hearts = props.FloatingHearts()

    def update(self, t, dt):
        k = progress(t, 0, 3.5)
        self.a.x = lerp(-20, 215, k)
        self.b.x = lerp(WIDTH + 20, 265, k)
        if k < 1:
            self.a.pose, self.b.pose = sm.walk(t), sm.walk(t + 1)
        elif t < 5.5:
            self.a.pose, self.b.pose = sm.wave(t), sm.wave(t + 0.4)
            self.a.mood = self.b.mood = "happy"
        else:
            self.a.pose = sm.blend(sm.pose(), sm.offer(), ease(progress(t, 5.5, 6.3)))
            self.b.pose = sm.pose(l_arm=30, l_elbow=60, r_arm=30, r_elbow=70)
        self.hearts.update(dt, *((240, 150) if t > 6.5 else (None, None)))

    def draw(self, canvas, t):
        props.stars(canvas, t)
        props.moon(canvas, 400, 45)
        props.tree(canvas, 70, GROUND, 1.2, sway=0.05 * math.sin(t * 1.5))
        props.bench(canvas, 400, GROUND)
        props.ground(canvas, GROUND)
        joints = self.a.draw(canvas)
        self.b.draw(canvas)
        if t > 5.5:
            props.flower(canvas, *joints["r_hand"], angle=15)
        if 6.3 < t < 9.5:
            props.speech_bubble(canvas, "For you.", self.a.x, self.a.joints["head_top"][1] - 2)
        self.hearts.draw(canvas)


class RainDemo(Scene):
    """Weather, a sad pose, a thought bubble and a breaking heart."""
    duration = 8.0

    def start(self):
        self.man = Stickman(240, GROUND, props.YELLOW)
        self.man.mood = "sad"
        self.rain = props.Rain(x1=195, x2=285, top=62, bottom=GROUND, count=45)

    def update(self, t, dt):
        self.rain.update(dt)
        self.man.pose = sm.blend(sm.pose(), sm.sad(), ease(progress(t, 0.5, 2)))

    def draw(self, canvas, t):
        props.ground(canvas, GROUND)
        self.rain.draw(canvas)
        props.cloud(canvas, 238, 50, 1.6, props.GREY)
        self.man.draw(canvas)
        props.broken_heart(canvas, 330, 130, 16, gap=6 * ease(progress(t, 3, 5)))
        if t > 2.5:
            props.speech_bubble(canvas, "Engine test:\nrain, poses, bubbles", 150, 150,
                                props.WHITE, 8, thought=True)


def build_scenes():
    return [
        TitleCard(["LOVE STORY", "engine demo"], 3.0),
        PrimitivesDemo(),
        MeetDemo(),
        RainDemo(),
        TitleCard(["Every pixel plotted by hand-written algorithms."], 3.0, boxed=False),
    ]


if __name__ == "__main__":
    Player(build_scenes()).run()
