"""Love Story - computer graphics class project.

Run with:   .venv/bin/python main.py
Controls:   SPACE pause, RIGHT/LEFT skip scene, R restart, ESC quit

The story
    1. A sunny morning. Grace says goodbye to her family and leaves for class.
    2. She arrives at the university. A classmate arrives in his car.
    3. They walk into a full classroom, the lecturer teaches, closes the class
       and leaves, and then everyone walks out.
    4. Outside, the boy proposes with flowers. She refuses.
    5. It rains on him, and his car breaks down.

(demo.py shows the drawing algorithms and transformations on their own.)
"""
import math
import random

from cg import props, sound, stickman as sm
from cg.canvas import WIDTH, HEIGHT
from cg.scene import Scene, TitleCard, Player, progress, ease, lerp
from cg.stickman import Stickman, ADULT, CHILD
from cg.transform import Matrix

GROUND = 220

# The characters' names - change them here and the whole story follows.
GIRL_NAME = "Grace"
BOY_NAME = "Daniel"

SKY = (135, 200, 240)
GRASS = (95, 175, 95)
STORM_SKY = (72, 78, 100)
STORM_GRASS = (60, 105, 75)
GIRL = (190, 30, 120)
BOY = (20, 40, 140)
MUM = (200, 95, 40)
DAD = (40, 110, 60)
BROTHER = (0, 140, 170)
LECTURER = (45, 45, 50)
INK = (30, 30, 40)
PAPER = (255, 255, 255)


def ease_out(k):
    return 1 - (1 - k) ** 2


def drive_and_brake(t, start, x0, x1, speed, brake):
    """Where a vehicle is at time t if it leaves x0 at `start`, drives at a steady
    `speed` (pixels per second) and then brakes evenly to a stop at x1 over the
    last `brake` seconds. A steady speed keeps the pixel steps even; a short brake
    avoids a long, jerky crawl of one pixel every few frames."""
    brake_dist = speed * brake / 2
    cruise = (x1 - x0 - brake_dist) / speed            # seconds at full speed
    s = t - start
    if s <= 0:
        return x0
    if s < cruise:
        return x0 + speed * s
    s -= cruise
    if s < brake:
        return x1 - brake_dist + speed * s - speed * s * s / (2 * brake)
    return x1


def person(x, color, scale=ADULT, y=GROUND, **kw):
    """A story character, at the scale that fits the buildings and the car."""
    return Stickman(x, y, color, scale=scale, **kw)


def say(canvas, who, text, thought=False):
    """Speech bubble above a figure's head."""
    props.speech_bubble(canvas, text, who.x, who.joints["head_top"][1] - 2,
                        INK, 8, thought, fill=PAPER)


def caption(canvas, text):
    canvas.text(text, WIDTH / 2, 250, 8, PAPER)


def outdoors(canvas, t, grass=GRASS, sunny=True):
    """Shared backdrop: sun, drifting clouds, a flock of birds and the grass."""
    if sunny:
        props.sun(canvas, 60, 45, 15, t)
        for i, (speed, y, size) in enumerate(((7, 40, 1.3), (11, 70, 0.9), (5, 28, 1.0))):
            x = (150 + i * 170 + t * speed) % (WIDTH + 120) - 60
            props.cloud(canvas, x, y, size)
        props.flock(canvas, t, y=95)
        props.flock(canvas, t + 6, count=3, y=60, speed=30)
    canvas.set_color(grass)
    canvas.fill_rect(0, GROUND, WIDTH, HEIGHT - GROUND)


class Morning(Scene):
    """Scene 1 - a sunny day; the girl says goodbye to her family and leaves home."""
    duration = 15.0
    background = SKY
    music = "happy"
    HOUSE = 95
    DOOR = HOUSE + props.HOME_DOOR

    def start(self):
        self.girl = person(self.DOOR, GIRL, hair=True, dress=True)
        self.girl.mood = "happy"
        self.mum = person(170, MUM, facing=-1, hair=True, dress=True)
        self.dad = person(196, DAD, facing=-1)
        self.brother = person(234, BROTHER, scale=CHILD, facing=-1)
        self.family = (self.mum, self.dad, self.brother)
        for f in self.family:
            f.mood = "happy"

    def update(self, t, dt):
        g, mum, dad, bro = self.girl, self.mum, self.dad, self.brother
        g.visible = t > 0.8
        for f in self.family:
            f.pose = sm.pose()

        if t < 2.0:                                   # out of the front door
            g.x, g.pose = lerp(self.DOOR, 154, progress(t, 0.8, 2.0)), sm.walk(t)
        elif t < 4.2:                                 # a hug from Mum
            k = ease(progress(t, 2.0, 2.4)) * (1 - ease(progress(t, 3.8, 4.2)))
            g.pose = sm.blend(sm.pose(), sm.hug(), k)
            mum.pose = sm.blend(sm.pose(), sm.hug(), k)
        elif t < 7.6:                                 # Dad's advice, and goodbye
            g.pose = sm.wave(t) if t > 6.0 else sm.pose()
        elif t < 8.8:                                 # over to her little brother
            g.x, g.pose = lerp(154, 218, progress(t, 7.6, 8.8)), sm.walk(t)
        elif t < 10.4:                                # a pat on the head
            g.pose = sm.pose(r_arm=100 + 10 * math.sin(t * 12), r_elbow=10)
            bro.pose = sm.wave(t)
        else:                                         # off to class
            g.x, g.pose = lerp(218, 520, progress(t, 10.4, 15)), sm.walk(t)

        if 10.4 <= t < 13.2:                          # the family waves her off ...
            for f in self.family:
                f.facing, f.pose = 1, sm.wave(t + f.x)
        elif t >= 13.2:                               # ... then goes back inside
            for f in self.family:
                f.facing = -1
                f.x = max(self.DOOR, f.x - 45 * dt)
                f.pose = sm.walk(t + f.x)
                f.visible = f.x > self.DOOR + 1

    def draw(self, canvas, t):
        outdoors(canvas, t)
        props.home(canvas, self.HOUSE, GROUND)
        props.tree(canvas, 410, GROUND, 1.8, sway=0.04 * math.sin(t * 1.5))
        for fx, color in ((260, props.RED), (300, props.YELLOW), (340, props.PINK), (460, props.RED)):
            props.flower(canvas, fx, GROUND + 14, 0.8, color, angle=6 * math.sin(t * 2 + fx))
        for f in self.family:
            f.draw(canvas)
        self.girl.draw(canvas)

        if 2.4 < t < 4.2:
            say(canvas, self.mum, "Take care, dear!")
        if 4.2 < t < 6.0:
            say(canvas, self.dad, "Study hard, %s!" % GIRL_NAME)
        if 6.0 < t < 7.6:
            say(canvas, self.girl, "Bye, Mum! Bye, Dad!")
        if 8.8 < t < 10.4:
            say(canvas, self.brother, "Bye, %s!" % GIRL_NAME)
        if 10.6 < t < 12.2:
            say(canvas, self.girl, "Off to class!")
        caption(canvas, "A sunny morning. %s says goodbye to her family and leaves for class."
                % GIRL_NAME)


class Arrival(Scene):
    """Scene 2 - she walks to the university; he arrives by car."""
    duration = 12.0
    background = SKY
    music = "happy"
    DOOR = 340
    PARK = 95                                         # where the car stops
    STEP_OUT = 185                                    # where he stands once out of the car

    def start(self):
        self.girl = person(-20, GIRL, hair=True, dress=True)
        self.boy = person(self.STEP_OUT, BOY)
        self.car = props.Car(-70, GROUND)
        self.car.occupied = True

    def update(self, t, dt):
        g, b, car = self.girl, self.boy, self.car
        self.cue(t, 4.3, "horn")
        # The girl walks in, glances back at the car, then goes inside.
        if t < 4.5:
            g.x, g.pose = lerp(-20, 290, progress(t, 0, 4.5)), sm.walk(t)
        elif t < 9:
            g.pose, g.facing = sm.pose(), (-1 if t > 5.5 else 1)
        else:
            g.facing = 1
            g.x, g.pose = lerp(290, self.DOOR, progress(t, 9, 10.5)), sm.walk(t)
        g.visible = t < 10.5

        # The car drives in and brakes; its wheels turn to match the distance.
        car.drive(drive_and_brake(t, 2.5, -70, self.PARK, speed=90, brake=0.8) - car.x)
        car.occupied = t < 6.8

        b.visible = 6.8 <= t < 11.8
        if t < 9:
            b.pose, b.mood = sm.wave(t), "happy"
        elif t < 9.8:
            b.pose = sm.pose()
        else:
            b.x, b.pose = lerp(self.STEP_OUT, self.DOOR, progress(t, 9.8, 11.8)), sm.walk(t)

    def draw(self, canvas, t):
        outdoors(canvas, t)
        props.university(canvas, self.DOOR, GROUND)
        props.tree(canvas, 30, GROUND, 1.5, sway=0.04 * math.sin(t * 1.5))
        self.car.draw(canvas)
        self.girl.draw(canvas)
        self.boy.draw(canvas)
        if 4.3 < t < 6:
            canvas.text("BEEP! BEEP!", self.car.x, GROUND - 56, 8, INK)
        if 7 < t < 9:
            say(canvas, self.boy, "Hello, %s!" % GIRL_NAME)
        if 7.8 < t < 9:
            say(canvas, self.girl, "Hi, %s." % BOY_NAME)
        caption(canvas, "At the university, her classmate %s arrives in his car." % BOY_NAME)


class Lecture(Scene):
    """Scene 3 - a full classroom: they walk in, the lecturer teaches, everyone leaves."""
    duration = 21.0
    background = (236, 226, 206)
    music = "happy"
    DOOR = 456
    FLOOR = GROUND - 30                               # where the back wall meets the floor
    BACK_ROW = GROUND - 22                            # the back row stands further away...
    BACK_SCALE = 0.58                                 # ... so it is drawn a little smaller
    STAGE = GROUND - 8                                # the lecturer's low platform
    SEATS = (300, 350)                                # Grace's seat, Daniel's seat (front row)
    BOARD = (37, 95, 176, 77)                         # x, y, w, h - in reach from the platform

    # Classmates: seat x, row, colour, hair, dress, habit during the lesson, when they leave
    CLASSMATES = [
        (250, "front", (205, 120, 30), False, False, "hand", 16.0),
        (400, "front", (20, 130, 120), True, True, "notes", 16.6),
        (275, "back", (130, 70, 170), True, False, "look", 16.3),
        (325, "back", (160, 45, 45), False, False, "sleepy", 17.0),
        (375, "back", (70, 100, 175), True, True, "notes", 16.8),
        (425, "back", (110, 110, 40), False, False, "nod", 16.1),
    ]

    def start(self):
        rng = random.Random(4)                        # same "random" classmates every run
        self.lecturer = person(-20, LECTURER, y=self.STAGE)
        self.girl = person(self.DOOR, GIRL, facing=-1, hair=True, dress=True)
        self.boy = person(self.DOOR, BOY, facing=-1)
        self.hearts = props.FloatingHearts()
        self.classmates = []
        for x, row, color, hair, dress, habit, leave in self.CLASSMATES:
            back = row == "back"
            c = person(x, color, scale=self.BACK_SCALE if back else ADULT,
                       y=self.BACK_ROW if back else GROUND, facing=-1, hair=hair, dress=dress)
            c.seat, c.back, c.habit, c.leave = x, back, habit, leave
            c.phase = rng.uniform(0, 6)
            self.classmates.append(c)
        self.sleeper = next(c for c in self.classmates if c.habit == "sleepy")

    def attend(self, who, seat, t, arrive, leave):
        """One student's whole lesson: walk in from the door, sit down,
        and at `leave` stand up and walk back out."""
        walk_in = abs(self.DOOR - seat) / 60.0        # seconds, at 60 pixels/second
        who.visible = arrive <= t < leave + 0.5 + walk_in
        if t < arrive + walk_in:                      # walking in
            who.facing = -1
            who.x = lerp(self.DOOR, seat, progress(t, arrive, arrive + walk_in))
            who.pose = sm.walk(t)
        elif t < leave:                               # sitting down, then seated
            who.x = seat
            who.pose = sm.blend(sm.pose(), sm.sit(), ease(progress(t, arrive + walk_in,
                                                                   arrive + walk_in + 0.5)))
        elif t < leave + 0.5:                         # standing up
            who.pose = sm.blend(sm.sit(), sm.pose(), ease(progress(t, leave, leave + 0.5)))
        else:                                         # walking out
            who.facing = 1
            who.x = lerp(seat, self.DOOR, progress(t, leave + 0.5, leave + 0.5 + walk_in))
            who.pose = sm.walk(t)

    def habit(self, c, t):
        """Small idle motions so the classmates look alive during the lesson."""
        lesson = 9.5 < t < 15
        p = c.pose
        if c.habit == "notes" and lesson:
            p["r_elbow"] = 45 + 10 * math.sin(t * 12 + c.phase)
        elif c.habit == "hand" and 11.0 < t < 12.6:
            p["r_arm"], p["r_elbow"] = 165, 0
        elif c.habit == "look":
            p["head"] = 12 * math.sin(t * 0.8 + c.phase)
        elif c.habit == "nod" and lesson:
            p["head"] = 8 * math.sin(t * 3 + c.phase)
        elif c.habit == "sleepy":
            droop = ease(progress(t, 10.5, 12)) * (1 - ease(progress(t, 15, 15.3)))
            p["head"], p["lean"] = p["head"] + 30 * droop, p["lean"] + 8 * droop

    def update(self, t, dt):
        for c in self.classmates:                     # already seated when the scene starts
            self.attend(c, c.seat, t, arrive=-30, leave=c.leave)
            if t < c.leave:
                self.habit(c, t)
        self.attend(self.girl, self.SEATS[0], t, arrive=0.4, leave=17.6)
        self.attend(self.boy, self.SEATS[1], t, arrive=1.6, leave=17.3)
        if 9.5 < t < 16.5:
            self.girl.pose["r_elbow"] = 45 + 10 * math.sin(t * 12)  # taking notes
        dreaming = 10.5 < t < 14.5
        self.boy.mood = "happy" if dreaming else "neutral"
        self.hearts.update(dt, *((self.boy.x - 6, GROUND - 46) if dreaming else (None, None)), rate=3)

        lec = self.lecturer
        if t < 6.5:                                   # walks in once they are seated
            lec.x = lerp(-20, 196, progress(t, 3.6, 6.2))
            lec.pose = sm.walk(t) if 3.6 < t < 6.2 else sm.pose()
        elif t < 9.5:                                 # writing on the board
            lec.facing = -1
            lec.pose = sm.pose(r_arm=140 + 8 * math.sin(t * 9), r_elbow=10)
        elif t < 15:                                  # standing in front, teaching the class
            lec.facing = 1
            lec.pose = sm.pose(l_arm=-115, l_elbow=0, r_arm=35, r_elbow=50 + 15 * math.sin(t * 5))
        elif t < 16.6:                                # closes the class with a wave
            lec.pose = sm.wave(t)
        else:                                         # and leaves the way he came
            lec.facing = -1
            lec.x, lec.pose = lerp(196, -20, progress(t, 16.6, 19.2)), sm.walk(t)

    def draw(self, canvas, t):
        # Floor, window, wall clock and the classroom door
        canvas.set_color((165, 125, 85))
        canvas.fill_rect(0, self.FLOOR, WIDTH, HEIGHT - self.FLOOR)
        canvas.set_color((140, 105, 70))
        canvas.line(0, self.FLOOR, WIDTH - 1, self.FLOOR)
        canvas.set_color((130, 90, 60))
        canvas.fill_rect(0, self.STAGE, 228, GROUND - self.STAGE)        # lecturer's platform
        canvas.set_color((105, 70, 45))
        canvas.rect(0, self.STAGE, 228, GROUND - self.STAGE)
        canvas.set_color(SKY)
        canvas.fill_rect(345, 40, 56, 44)
        props.sun(canvas, 385, 54, 6, t)
        canvas.set_color((120, 80, 50))
        canvas.rect(345, 40, 56, 44)
        canvas.line(373, 40, 373, 84)
        canvas.set_color(PAPER)
        canvas.fill_circle(280, 50, 13)
        canvas.set_color(INK)
        canvas.circle(280, 50, 13)
        canvas.line(280, 50, *Matrix.rotate_about(t * 30, 280, 50).apply(280, 40))   # minute hand
        canvas.line(280, 50, *Matrix.rotate_about(60 + t * 2.5, 280, 50).apply(280, 44))
        door_top = self.FLOOR - 58
        canvas.set_color((90, 60, 40))
        canvas.fill_rect(self.DOOR - 16, door_top, 32, 58)
        canvas.set_color((60, 45, 40))
        canvas.fill_rect(self.DOOR - 13, door_top + 3, 26, 55)       # open doorway
        canvas.text("DOOR", self.DOOR, door_top - 7, 6, INK)

        # The board, written on as the lecturer writes
        bx, by, bw, bh = self.BOARD
        canvas.set_color((120, 80, 50))
        canvas.fill_rect(bx, by, bw, bh)
        canvas.set_color((30, 85, 65))
        canvas.fill_rect(bx + 3, by + 3, bw - 6, bh - 6)
        canvas.set_color((120, 80, 50))
        canvas.fill_rect(bx - 2, by + bh, bw + 4, 3)                 # chalk ledge
        if t > 6.9:
            canvas.text("COMPUTER GRAPHICS", bx + bw / 2, by + 14, 7, PAPER)
        if t > 7.7:
            canvas.text("Bresenham's line algorithm", bx + bw / 2, by + 28, 6, (255, 240, 150))
        k = progress(t, 8.1, 9.4)
        if k > 0:                                     # a chunky "pixel" line being drawn
            canvas.set_color(PAPER)
            canvas.set_thickness(3)
            canvas.line(bx + 25, by + 68, bx + 25 + 120 * k, by + 68 - 26 * k)
            canvas.set_thickness(1)

        # Back row first (further away), then the front row, then the lecturer.
        back = [c for c in self.classmates if c.back]
        front = [c for c in self.classmates if not c.back]
        for c in back:
            props.chair_and_desk(canvas, c.seat, self.BACK_ROW, -1, scale=c.scale)
            c.draw(canvas)
        for c in front:
            props.chair_and_desk(canvas, c.seat, GROUND, -1, scale=c.scale)
        for seat in self.SEATS:
            props.chair_and_desk(canvas, seat, GROUND, -1, scale=ADULT)
        for c in front:
            c.draw(canvas)
        self.girl.draw(canvas)
        self.boy.draw(canvas)
        self.lecturer.draw(canvas)
        self.hearts.draw(canvas)

        s = self.sleeper
        if 11.5 < t < 15 and s.visible:
            hx, hy = s.joints["head_top"]
            canvas.text("z Z", hx + 7 + 2 * math.sin(t * 3), hy - 4, 6, INK)
        if 5 < t < 6.5:
            say(canvas, self.lecturer, "Good morning, class!")
        if 9.8 < t < 13.5:
            say(canvas, self.lecturer, "Today we draw lines,\none pixel at a time.")
        if 15 < t < 16.6:
            say(canvas, self.lecturer, "Class dismissed!")
        if t < 3.6:
            caption(canvas, "%s and %s walk into class and take their seats." % (GIRL_NAME, BOY_NAME))
        elif t < 15:
            caption(canvas, "The lecturer stands in front of the class and teaches.")
        else:
            caption(canvas, "Class is over. The lecturer leaves, then the students.")


class Proposal(Scene):
    """Scene 4 - he proposes with flowers; she says no."""
    duration = 13.5
    background = SKY
    music = "happy"
    DOOR = 340

    def start(self):
        self.girl = person(self.DOOR, GIRL, facing=-1, hair=True, dress=True)
        self.boy = person(160, BOY)
        self.boy.mood = "happy"
        self.car = props.Car(80, GROUND)
        self.hearts = props.FloatingHearts()
        self.droop = 0.0

    def update(self, t, dt):
        g, b = self.girl, self.boy
        sound.music("sad" if t > 7.8 else "happy")     # the mood turns with her answer
        g.visible = t > 1.5
        if t < 3.2:                                   # both walk to the middle
            b.x = lerp(160, 225, progress(t, 0, 2.5))
            b.pose = sm.walk(t) if t < 2.5 else sm.pose()
            b.pose["r_arm"], b.pose["r_elbow"] = 45, 30
            g.x, g.pose = lerp(self.DOOR, 258, progress(t, 1.5, 3.2)), sm.walk(t)
        elif t < 7.5:                                 # he kneels and asks
            b.pose = sm.blend(sm.pose(r_arm=45, r_elbow=30), sm.kneel(), ease(progress(t, 3.2, 4.2)))
            g.pose = sm.pose()
        elif t < 10.3:                                # she refuses
            g.pose, g.mood = sm.blend(sm.pose(), sm.refuse(), ease(progress(t, 7.5, 8))), "neutral"
            b.mood = "sad"
        else:                                         # she walks away; he gets up
            g.facing = 1
            g.x, g.pose = lerp(258, 520, progress(t, 10.3, 13.5)), sm.walk(t)
            b.pose = sm.blend(sm.kneel(), sm.sad(), ease(progress(t, 10.3, 11.8)))
            self.droop = ease(progress(t, 10.3, 12))
        asking = 4.2 < t < 7.5
        self.hearts.update(dt, *((242, GROUND - 48) if asking else (None, None)))

    def draw(self, canvas, t):
        outdoors(canvas, t)
        props.university(canvas, self.DOOR, GROUND)
        props.tree(canvas, 30, GROUND, 1.5, sway=0.04 * math.sin(t * 1.5))
        self.car.draw(canvas)
        self.girl.draw(canvas)
        hand = self.boy.draw(canvas)["r_hand"]
        props.bouquet(canvas, hand[0], hand[1], angle=lerp(20, 165, self.droop), size=0.7)
        self.hearts.draw(canvas)
        if 4.2 < t < 7.5:
            say(canvas, self.boy, "%s, will you be\nmy girlfriend?" % GIRL_NAME)
        if 7.8 < t < 10.3:
            say(canvas, self.girl, "No, %s. I came\nhere to study!" % BOY_NAME)
        caption(canvas, "After class, %s waits outside with flowers..." % BOY_NAME)


class Heartbreak(Scene):
    """Scene 5 - the rain finds him, and then the car gives up too."""
    duration = 17.0
    music = "sad"

    def start(self):
        self.boy = person(225, BOY)
        self.boy.mood = "sad"
        self.boy.pose = sm.sad()
        self.car = props.Car(80, GROUND)
        self.cloud_x = 540.0
        self.rain = props.Rain(x1=self.cloud_x - 42, x2=self.cloud_x + 42, top=72,
                               bottom=GROUND, count=45)
        self.smoke = props.Smoke()
        self.storm = 0.0
        self.background = SKY

    def update(self, t, dt):
        b, car = self.boy, self.car
        if t > 3:
            sound.loop("rain")
        self.cue(t, 10.8, "engine")
        self.cue(t, 12.5, "bang")
        self.storm = ease(progress(t, 0.3, 3.5))
        self.background = props.mix(SKY, STORM_SKY, self.storm)

        if 7 <= t < 10:                               # trudges back to the car
            b.facing = -1
            b.x, b.pose = lerp(225, 112, progress(t, 7, 10)), sm.walk(t, 0.7)
            b.pose["head"], b.pose["lean"] = 25, 10
        b.visible = t < 10
        car.occupied = t >= 10

        # The rain cloud drifts in, parks over him and follows wherever he goes.
        target = b.x if t < 10 else car.x
        new_x = lerp(540, target, ease(progress(t, 0.5, 3.5)))
        self.rain.move(new_x - self.cloud_x)
        self.cloud_x = new_x
        self.rain.update(dt)

        # The car shudders, then breaks down.
        car.shake = 1.3 * math.sin(t * 45) if 10.8 < t < 12.5 else 0
        car.broken = ease(progress(t, 12.5, 13))
        car.loose = 55 * ease_out(progress(t, 12.5, 15.5))
        self.smoke.update(dt, *(car.point(27, -22) if t > 12.5 else (None, None)))

    def draw(self, canvas, t):
        grass = props.mix(GRASS, STORM_GRASS, self.storm)
        canvas.set_color(grass)
        canvas.fill_rect(0, GROUND, WIDTH, HEIGHT - GROUND)
        # Grey clouds slide in from both sides and swallow the sun.
        props.sun(canvas, 60, 45, 15, t, props.mix(props.YELLOW, (150, 150, 130), self.storm))
        grey = props.mix(props.WHITE, (120, 122, 135), self.storm)
        props.cloud(canvas, lerp(-70, 45, self.storm), 42, 2.0, grey)
        props.cloud(canvas, lerp(200, 105, self.storm), 52, 1.6, grey)
        props.cloud(canvas, lerp(560, 400, self.storm), 38, 1.8, grey)

        props.university(canvas, 340, GROUND)
        props.tree(canvas, 30, GROUND, 1.5, sway=0.1 * math.sin(t * 3) * self.storm)
        props.bouquet(canvas, 238, GROUND + 3, angle=80, size=0.7)    # dropped flowers
        self.car.draw(canvas)
        self.smoke.draw(canvas)
        self.boy.draw(canvas)
        if t > 3:
            self.rain.draw(canvas, (190, 215, 255))
        props.cloud(canvas, self.cloud_x, 58, 1.5, (95, 97, 110))

        if 4 < t < 7:
            props.broken_heart(canvas, self.boy.x + 30, 168, 11,
                               gap=4 * ease(progress(t, 4.5, 6)))
        if 10.8 < t < 12.5 and int(t * 6) % 2 == 0:
            canvas.text("vrr... vrr...", self.car.x, GROUND - 56, 8, PAPER)
        if 12.5 < t < 13.5:
            canvas.text("BANG!", self.car.x + 34, GROUND - 66, 12, props.YELLOW)
        if t > 13.8:
            props.speech_bubble(canvas, "Not my day...", *self.car.point(4, -36),
                                INK, 8, thought=True, fill=PAPER)
        caption(canvas, "Then the rain came... and the car broke down.")


def build_scenes():
    return [
        TitleCard(["LOVE STORY", "a computer graphics project"], 3.5, music="happy"),
        Morning(),
        Arrival(),
        Lecture(),
        Proposal(),
        Heartbreak(),
        TitleCard(["A car can carry you to class,", "but it cannot carry her heart."], 4.5, music="sad"),
        TitleCard(["THE END"], 3.0, boxed=False, music="sad"),
    ]


if __name__ == "__main__":
    Player(build_scenes()).run()
