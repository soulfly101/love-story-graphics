"""Scenes and the player that runs them in order.

A Scene has a `duration` in seconds and two methods:
    update(t, dt)   - move things (t = seconds since the scene started)
    draw(canvas, t) - draw one frame

Controls while playing: SPACE pause, RIGHT next scene, LEFT previous scene,
R restart, ESC quit.
"""
import pygame

from . import sound
from .canvas import Canvas, WIDTH, HEIGHT

FPS = 30
FADE = 0.5      # seconds of fade in / fade out per scene


# --- timing helpers -----------------------------------------------------------
def clamp01(v):
    return max(0.0, min(1.0, v))


def progress(t, start, end):
    """0 before `start`, 1 after `end`, linear in between."""
    return clamp01((t - start) / (end - start))


def ease(k):
    """Smoothstep: slow start and slow stop."""
    k = clamp01(k)
    return k * k * (3 - 2 * k)


def lerp(a, b, k):
    return a + (b - a) * k


class Scene:
    duration = 5.0
    background = (0, 0, 0)
    music = None            # "happy", "sad" or None for silence

    def cue(self, t, when, name):
        """Play a sound effect once, the first frame after time `when`."""
        fired = self.__dict__.setdefault("_fired", set())
        if t >= when and (when, name) not in fired:
            fired.add((when, name))
            sound.play(name)

    def start(self):
        """Called each time the scene begins; set up the actors here."""

    def update(self, t, dt):
        pass

    def draw(self, canvas, t):
        pass


class TitleCard(Scene):
    """Lines of centred text on a plain background."""

    def __init__(self, lines, duration=3.5, color=(255, 255, 255), size=11, boxed=True,
                 music=None):
        self.music = music
        self.lines = lines if isinstance(lines, (list, tuple)) else [lines]
        self.duration = duration
        self.color = color
        self.size = size
        self.boxed = boxed

    def draw(self, canvas, t):
        gap = self.size + 6
        top = HEIGHT / 2 - gap * (len(self.lines) - 1) / 2
        if self.boxed:
            w = max(canvas.text_size(line, self.size)[0] for line in self.lines) + 30
            h = gap * len(self.lines) + 16
            canvas.set_color(self.color)
            canvas.rect(WIDTH / 2 - w / 2, HEIGHT / 2 - h / 2, w, h)
        for i, line in enumerate(self.lines):
            canvas.text(line, WIDTH / 2, top + i * gap, self.size, self.color)


class Player:
    def __init__(self, scenes, title="Love Story", scale=2):
        pygame.init()
        self.scenes = scenes
        self.canvas = Canvas(scale)
        self.window = pygame.display.set_mode((WIDTH * scale, HEIGHT * scale))
        pygame.display.set_caption(title)
        self.clock = pygame.time.Clock()
        self.index = 0
        self.t = 0.0
        self.paused = False
        self.done = False
        sound.init()
        self._enter(self.scenes[0])

    def _enter(self, scene):
        scene._fired = set()
        sound.stop_loops()
        sound.music(scene.music)
        scene.start()

    def goto(self, index):
        if index >= len(self.scenes):
            self.done = True
            return
        self.index = max(0, index)
        self.t = 0.0
        self._enter(self.scenes[self.index])

    def step(self, dt):
        """Advance the animation by dt seconds and draw one frame."""
        scene = self.scenes[self.index]
        if not self.paused:
            self.t += dt
            scene.update(self.t, dt)
        self.canvas.clear(scene.background)
        scene.draw(self.canvas, self.t)
        fade = max(1 - self.t / FADE, 1 - (scene.duration - self.t) / FADE, 0)
        self.canvas.present(self.window, fade)
        pygame.display.flip()
        if self.t >= scene.duration:
            self.goto(self.index + 1)

    def run(self):
        while not self.done:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.done = True
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        self.done = True
                    elif event.key == pygame.K_SPACE:
                        self.paused = not self.paused
                        sound.pause(self.paused)
                    elif event.key == pygame.K_RIGHT:
                        self.goto(self.index + 1)
                    elif event.key == pygame.K_LEFT:
                        self.goto(self.index - 1)
                    elif event.key == pygame.K_r:
                        self.goto(0)
            if not self.done:
                self.step(self.clock.tick(FPS) / 1000.0)
        pygame.quit()
