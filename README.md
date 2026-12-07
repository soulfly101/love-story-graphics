# Love Story — a computer graphics project

A short animated story drawn entirely with hand-written raster algorithms and 2D
transformation matrices. Pygame is only used to open the window, write single pixels and
horizontal spans, render text, play finished sound buffers and keep time — every line,
circle, fill, pose and particle is computed by the code in [`cg/`](cg/).

![Story, part 1](screenshots/story-part1.png)

## The story

1. **Morning** — a sunny day with drifting clouds and birds. Grace hugs her mum, gets advice
   from her dad, pats her little brother on the head, and leaves for class while the family
   waves her off.
2. **Arrival** — she walks to the university; her classmate Daniel arrives in his car.
3. **Lecture** — they join a full classroom (two rows of classmates: one takes notes, one
   raises a hand, one nods off), the lecturer teaches Bresenham's line algorithm from his
   platform, dismisses the class and leaves, then everyone walks out.
4. **Proposal** — outside, Daniel kneels with flowers. Grace says no.
5. **Heartbreak** — a rain cloud follows him, and then his car breaks down.

About 90 seconds in total, with title cards and synthesised music and sound effects.

Everything is drawn to one scale: adults are ~45 px tall (about 1.7 m, so 1 px ≈ 4 cm),
which makes doors ~52 px, the house ~100 px to the roof, the two-storey university
~170 px, and the car just under head height and over twice a person's length.
The scales live in `cg/stickman.py` (`ADULT`, `CHILD`) and `cg/props.py` (`Car(size=...)`).

## Setup and running

Requires Python 3.9+.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

```bash
.venv/bin/python main.py      # the story
.venv/bin/python demo.py      # engine demo: algorithms, transforms, poses, particles
```

| Key | Action |
|---|---|
| Space | Pause / resume |
| → / ← | Next / previous scene |
| R | Restart |
| Esc | Quit |

The characters' names are set by `GIRL_NAME` and `BOY_NAME` at the top of
[`main.py`](main.py); every caption and speech bubble follows them.

## What is implemented by hand

| Technique | Where |
|---|---|
| DDA and Bresenham lines (all octants) | [`cg/algorithms.py`](cg/algorithms.py) |
| Midpoint circle and midpoint ellipse | [`cg/algorithms.py`](cg/algorithms.py) |
| Filled circles from midpoint spans; scan-line polygon fill with an edge table and active edge list (even-odd rule) | [`cg/algorithms.py`](cg/algorithms.py) |
| Cubic Bézier curves (de Casteljau) — hair and faces | [`cg/algorithms.py`](cg/algorithms.py) |
| 3×3 homogeneous matrices: translate, rotate, scale, shear, reflect, rotate/scale about a point | [`cg/transform.py`](cg/transform.py) |
| Hierarchical skeleton (hip → shoulder → elbow → hand), pose library and pose blending | [`cg/stickman.py`](cg/stickman.py) |
| Scenery and particle systems (rain, floating hearts, smoke), rolling car wheels | [`cg/props.py`](cg/props.py) |
| Music and sound effects synthesised from square, triangle, saw and noise waves | [`cg/sound.py`](cg/sound.py) |
| 480×270 logical canvas scaled 2× so the plotted pixels stay visible | [`cg/canvas.py`](cg/canvas.py) |
| Scene timeline, easing, fades and the player loop | [`cg/scene.py`](cg/scene.py) |

## Screenshots

![The lecture](screenshots/lecture-scene.png)

![Story, part 2](screenshots/story-part2.png)
