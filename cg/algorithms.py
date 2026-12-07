"""Classic raster algorithms, implemented by hand.

Each function takes a `plot(x, y)` or `span(x1, x2, y)` callback, so the
algorithms know nothing about pygame and can be tested on their own.

    dda_line            - Digital Differential Analyzer line
    bresenham_line      - Bresenham's integer line algorithm (all octants)
    midpoint_circle     - Midpoint circle algorithm (8-way symmetry)
    midpoint_ellipse    - Midpoint ellipse algorithm (two regions)
    fill_circle         - Midpoint circle, emitting horizontal spans
    scanline_fill       - Scan-line polygon fill: edge table + active edge list (even-odd rule)
    bezier_points       - Cubic Bezier curve by de Casteljau subdivision
"""
import math


def dda_line(x1, y1, x2, y2, plot):
    """DDA: step one unit along the longer axis, add a float increment on the other."""
    dx, dy = x2 - x1, y2 - y1
    steps = int(max(abs(dx), abs(dy)))
    if steps == 0:
        plot(int(round(x1)), int(round(y1)))
        return
    x_inc, y_inc = dx / steps, dy / steps
    x, y = float(x1), float(y1)
    for _ in range(steps + 1):
        plot(int(round(x)), int(round(y)))
        x += x_inc
        y += y_inc


def bresenham_line(x1, y1, x2, y2, plot):
    """Bresenham: integer-only line using an error term, valid for every slope."""
    x1, y1, x2, y2 = int(round(x1)), int(round(y1)), int(round(x2)), int(round(y2))
    dx, dy = abs(x2 - x1), abs(y2 - y1)
    sx = 1 if x1 < x2 else -1
    sy = 1 if y1 < y2 else -1
    err = dx - dy
    while True:
        plot(x1, y1)
        if x1 == x2 and y1 == y2:
            break
        e2 = 2 * err
        if e2 > -dy:      # step in x
            err -= dy
            x1 += sx
        if e2 < dx:       # step in y
            err += dx
            y1 += sy


def midpoint_circle(cx, cy, r, plot):
    """Midpoint circle: compute one octant, mirror it into the other seven."""
    cx, cy, r = int(round(cx)), int(round(cy)), int(round(r))
    if r <= 0:
        plot(cx, cy)
        return
    x, y = 0, r
    p = 1 - r                      # decision parameter
    while x <= y:
        for px, py in ((x, y), (y, x), (-x, y), (-y, x),
                       (x, -y), (y, -x), (-x, -y), (-y, -x)):
            plot(cx + px, cy + py)
        x += 1
        if p < 0:
            p += 2 * x + 1
        else:
            y -= 1
            p += 2 * (x - y) + 1


def fill_circle(cx, cy, r, span):
    """Filled circle: same midpoint walk, but join mirrored points with spans."""
    cx, cy, r = int(round(cx)), int(round(cy)), int(round(r))
    if r <= 0:
        span(cx, cx, cy)
        return
    x, y = 0, r
    p = 1 - r
    while x <= y:
        span(cx - x, cx + x, cy + y)
        span(cx - x, cx + x, cy - y)
        span(cx - y, cx + y, cy + x)
        span(cx - y, cx + y, cy - x)
        x += 1
        if p < 0:
            p += 2 * x + 1
        else:
            y -= 1
            p += 2 * (x - y) + 1


def midpoint_ellipse(cx, cy, rx, ry, plot):
    """Midpoint ellipse: region 1 (slope > -1) then region 2, 4-way symmetry."""
    cx, cy, rx, ry = int(round(cx)), int(round(cy)), int(round(rx)), int(round(ry))
    if rx <= 0 or ry <= 0:
        plot(cx, cy)
        return
    rx2, ry2 = rx * rx, ry * ry
    x, y = 0, ry
    px, py = 0, 2 * rx2 * y

    def plot4(x, y):
        plot(cx + x, cy + y)
        plot(cx - x, cy + y)
        plot(cx + x, cy - y)
        plot(cx - x, cy - y)

    # Region 1
    p = ry2 - rx2 * ry + 0.25 * rx2
    while px < py:
        plot4(x, y)
        x += 1
        px += 2 * ry2
        if p < 0:
            p += ry2 + px
        else:
            y -= 1
            py -= 2 * rx2
            p += ry2 + px - py
    # Region 2
    p = ry2 * (x + 0.5) ** 2 + rx2 * (y - 1) ** 2 - rx2 * ry2
    while y >= 0:
        plot4(x, y)
        y -= 1
        py -= 2 * rx2
        if p > 0:
            p += rx2 - py
        else:
            x += 1
            px += 2 * ry2
            p += rx2 - py + px


def scanline_fill(points, span):
    """Scan-line polygon fill with an edge table and an active edge list.

    1. Edge table: every non-horizontal edge, with the first and last scan line
       it crosses, its x on the first one, and how far x moves per scan line (1/m).
    2. Walk the scan lines top to bottom. Edges join the active list when the
       scan line reaches them and leave when it passes them.
    3. On each scan line, sort the active edges' x values and fill between them
       in pairs (even-odd rule), then step every active x by its 1/m.

    Scan lines are sampled at the pixel centre (y + 0.5).
    """
    if len(points) < 3:
        return
    edges = []
    n = len(points)
    for i in range(n):
        x1, y1 = points[i]
        x2, y2 = points[(i + 1) % n]
        if y1 == y2:
            continue                       # horizontal edges add no crossings
        if y1 > y2:
            x1, y1, x2, y2 = x2, y2, x1, y1
        first = math.ceil(y1 - 0.5)        # first y with y + 0.5 >= y1
        last = math.ceil(y2 - 0.5) - 1     # last y with y + 0.5 < y2
        if last < first:
            continue
        step = (x2 - x1) / (y2 - y1)
        edges.append([first, last, x1 + (first + 0.5 - y1) * step, step])
    if not edges:
        return
    edges.sort(key=lambda e: e[0])
    y, y_end = edges[0][0], max(e[1] for e in edges)
    active, i, n_edges = [], 0, len(edges)
    expires = y_end                        # the next scan line on which an active edge ends
    while y <= y_end:
        if i < n_edges and edges[i][0] <= y:              # edges joining here
            while i < n_edges and edges[i][0] <= y:
                active.append(edges[i])
                i += 1
            expires = min(e[1] for e in active)
        if len(active) == 2:               # the common case (any convex polygon): one span
            xa, xb = active[0][2], active[1][2]
            if xa > xb:
                xa, xb = xb, xa
            xa, xb = int(round(xa)), int(round(xb))
            if xb >= xa:
                span(xa, xb, y)
        else:
            xs = sorted(e[2] for e in active)
            for k in range(0, len(xs) - 1, 2):
                xa, xb = int(round(xs[k])), int(round(xs[k + 1]))
                if xb >= xa:
                    span(xa, xb, y)
        for e in active:
            e[2] += e[3]
        if y >= expires:                   # edges ending on this line leave the list
            active = [e for e in active if e[1] > y]
            expires = min((e[1] for e in active), default=y_end)
        y += 1


def bezier_points(p0, p1, p2, p3, segments=16):
    """Points along a cubic Bezier curve, using de Casteljau interpolation."""
    def lerp(a, b, t):
        return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)

    pts = []
    for i in range(segments + 1):
        t = i / segments
        a, b, c = lerp(p0, p1, t), lerp(p1, p2, t), lerp(p2, p3, t)
        d, e = lerp(a, b, t), lerp(b, c, t)
        pts.append(lerp(d, e, t))
    return pts
