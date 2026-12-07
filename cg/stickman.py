"""A jointed stick figure posed with hierarchical transformations.

The figure is a small skeleton. Each limb is drawn in its own local space
(a line pointing straight down from its joint) and placed on screen by
multiplying matrices down the chain, e.g.

    hand = Root @ Torso @ Shoulder-rotation @ Elbow-rotation

All pose angles are in degrees. 0 means "hanging straight down"; positive
swings the limb forward (the way the figure is facing).
"""
import math

from .transform import Matrix

# Body proportions in logical pixels (at scale 1)
HEAD_R = 8
TORSO = 24
SHOULDER = 21           # distance from hip up to the shoulders
UPPER_ARM = LOWER_ARM = 10
UPPER_LEG = LOWER_LEG = 13
HIP_HEIGHT = UPPER_LEG + LOWER_LEG

# Figure scales used by the story. At scale 1 a figure is ~66 px tall; ADULT makes it
# ~45 px so people stay shorter than doors, buildings and (nearly) the car.
ADULT = 0.68
CHILD = 0.48

DEFAULT_POSE = {
    "lean": 0, "head": 0, "hip_drop": 0,
    "l_arm": -8, "l_elbow": 6, "r_arm": 8, "r_elbow": 6,
    "l_leg": -10, "l_knee": 0, "r_leg": 10, "r_knee": 0,
}


def pose(**changes):
    """A standing pose with some angles overridden."""
    p = dict(DEFAULT_POSE)
    p.update(changes)
    return p


def blend(a, b, k):
    """Linear interpolation between two poses (k = 0 gives a, k = 1 gives b)."""
    k = max(0.0, min(1.0, k))
    return {key: a[key] + (b[key] - a[key]) * k for key in DEFAULT_POSE}


# --- ready-made poses -------------------------------------------------------
def walk(t, speed=1.0):
    """Walk cycle: arms and legs swing in opposite phase on a sine wave."""
    s = math.sin(t * 7 * speed)
    c = math.cos(t * 7 * speed)
    return pose(l_leg=28 * s, r_leg=-28 * s,
                l_knee=max(0, -30 * c), r_knee=max(0, 30 * c),
                l_arm=-24 * s, r_arm=24 * s, l_elbow=12, r_elbow=12,
                hip_drop=abs(c) * 1.5, lean=4)


def wave(t):
    return pose(r_arm=150, r_elbow=25 + 25 * math.sin(t * 10))


def offer():
    """One arm held out in front, e.g. holding a flower."""
    return pose(r_arm=75, r_elbow=15, lean=5)


def sad():
    return pose(lean=10, head=28, l_arm=-3, r_arm=3, l_elbow=2, r_elbow=2)


def cheer(t):
    b = 10 * math.sin(t * 12)
    return pose(l_arm=160 + b, r_arm=-160 - b, l_elbow=-10, r_elbow=10,
                hip_drop=-abs(math.sin(t * 6)) * 5)


def sit():
    return pose(hip_drop=12, l_leg=85, r_leg=80, l_knee=85, r_knee=80,
                l_arm=20, r_arm=25, l_elbow=40, r_elbow=40)


def kneel():
    """Down on one knee with one arm held out (the proposal pose)."""
    return pose(hip_drop=10, r_leg=80, r_knee=80, l_leg=-10, l_knee=90,
                r_arm=80, r_elbow=10, l_arm=-10, l_elbow=10, lean=4)


def refuse():
    """Hand up, palm out: 'stop'."""
    return pose(r_arm=75, r_elbow=70, l_arm=-5, lean=-4)


def hug():
    return pose(l_arm=70, r_arm=85, l_elbow=40, r_elbow=30, lean=8)


class Stickman:
    def __init__(self, x, y, color=(255, 255, 255), scale=1.0, facing=1,
                 hair=False, dress=False):
        self.x, self.y = x, y            # position of the feet on the ground
        self.color = color
        self.scale = scale
        self.facing = facing             # 1 = facing right, -1 = facing left
        self.hair = hair
        self.dress = dress
        self.pose = pose()
        self.mood = "neutral"            # "happy", "sad", "neutral" or None
        self.joints = {}                 # world positions, filled in by draw()
        self.visible = True

    def draw(self, canvas):
        if not self.visible:
            return self.joints
        p = self.pose
        canvas.set_color(self.color)

        # Root: model space -> screen. Reflect first when facing left.
        root = Matrix.translate(self.x, self.y) @ Matrix.scale(self.scale)
        if self.facing < 0:
            root = root @ Matrix.reflect_x()
        hip = root @ Matrix.translate(0, -HIP_HEIGHT + p["hip_drop"])
        # The torso points UP from the hip, so its forward lean is the opposite
        # rotation sense to the limbs, which point down.
        torso = hip @ Matrix.rotate(p["lean"])

        def limb(parent, angle, bend, upper, lower, bend_sign):
            """Two-segment limb. Returns (joint, middle, end) in screen space."""
            a = parent @ Matrix.rotate(-angle)
            b = a @ Matrix.translate(0, upper) @ Matrix.rotate(bend_sign * bend)
            return a.apply(0, 0), a.apply(0, upper), b.apply(0, lower)

        j = self.joints
        # Legs hang from the hip; knees bend backwards (+), elbows forwards (-).
        for side in ("l", "r"):
            h, knee, foot = limb(hip, p[side + "_leg"], p[side + "_knee"],
                                 UPPER_LEG, LOWER_LEG, +1)
            canvas.line(*h, *knee)
            canvas.line(*knee, *foot)
            j[side + "_foot"] = foot

        # Torso and neck
        hip_pt = torso.apply(0, 0)
        neck = torso.apply(0, -TORSO)
        canvas.line(*hip_pt, *neck)
        j["hip"], j["neck"] = hip_pt, neck

        if self.dress:
            canvas.fill_polygon(torso.apply_all([(0, -12), (-9, 6), (9, 6)]))

        # Arms hang from the shoulders
        shoulder = torso @ Matrix.translate(0, -SHOULDER)
        for side in ("l", "r"):
            s, elbow, hand = limb(shoulder, p[side + "_arm"], p[side + "_elbow"],
                                  UPPER_ARM, LOWER_ARM, -1)
            canvas.line(*s, *elbow)
            canvas.line(*elbow, *hand)
            j[side + "_hand"] = hand

        # Head: rotates about the neck
        head = torso @ Matrix.translate(0, -TORSO) @ Matrix.rotate(p["head"])
        hx, hy = head.apply(0, -HEAD_R)
        r = HEAD_R * self.scale
        canvas.circle(hx, hy, r)
        j["head"] = (hx, hy)
        j["head_top"] = (hx, hy - r)

        if self.hair:
            for dx in (-1.0, -0.6):
                top = head.apply(dx * HEAD_R * 0.9, -HEAD_R * 1.7)
                mid = head.apply(dx * HEAD_R * 1.6, -HEAD_R * 0.6)
                end = head.apply(dx * HEAD_R * 1.2, HEAD_R * 0.9)
                canvas.bezier(top, mid, mid, end, 8)

        if self.mood and r >= 3:
            # Eyes and mouth, positioned in head space so they tilt with it
            for ex in (0.5, 3.5):
                canvas.plot(*map(lambda v: int(round(v)), head.apply(ex, -HEAD_R - 2)))
            dip = {"happy": 2, "sad": -2}.get(self.mood, 0)
            a = head.apply(0.5, -HEAD_R + 3)
            m = head.apply(2.5, -HEAD_R + 3 + dip)
            b = head.apply(4.5, -HEAD_R + 3)
            canvas.bezier(a, m, m, b, 6)
        return j
