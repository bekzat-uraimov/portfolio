"""Draws the brush and cut paper illustrations into templates/art/.

Run `python tools/draw_art.py` after changing a drawing. The output is
committed, so the site itself still has no build step.

Parts marked with `on` show only on those steps of the project story. The page
toggles them, see the player at the bottom of templates/index.html.
"""

import math
import random
from pathlib import Path

OUT = Path(__file__).parent.parent / "templates" / "art"
INK = "#141413"
PAPER = "#FAF9F5"
RED = "#D9302B"
MUTED = "#5E5D59"
TINT = "#EBE9DF"  # same as --card on the page
LINE = 4.5


def resample(points, step, closed=False):
    """Catmull-Rom through the points, sampled about every `step` units."""
    n = len(points)
    at = (lambda i: points[i % n]) if closed else (lambda i: points[max(0, min(n - 1, i))])
    out = []
    for i in range(n if closed else n - 1):
        p0, p1, p2, p3 = at(i - 1), at(i), at(i + 1), at(i + 2)
        count = max(2, int(math.dist(p1, p2) / step))
        for k in range(count):
            t = k / count
            out.append(tuple(
                0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t**2 + (3 * b - a - 3 * c + d) * t**3)
                for a, b, c, d in zip(p0, p1, p2, p3)
            ))
    if not closed:
        out.append(points[-1])
    return out


def path(points):
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in points) + "Z"


def outline(points, width, seed):
    """Outline of one pen stroke: almost even width, a slight hand wobble, round ends."""
    rng = random.Random(seed)
    pts = resample(points, 7)
    lengths = [0]
    for a, b in zip(pts, pts[1:]):
        lengths.append(lengths[-1] + math.dist(a, b))
    total = lengths[-1] or 1
    phase, waves = rng.uniform(0, 6.28), total / 130
    half = width / 2
    left, right = [], []
    for i, (x, y) in enumerate(pts):
        ax, ay = pts[max(0, i - 1)]
        bx, by = pts[min(len(pts) - 1, i + 1)]
        d = math.hypot(bx - ax, by - ay) or 1
        nx, ny = -(by - ay) / d, (bx - ax) / d
        swell = 1 + 0.07 * math.sin(phase + lengths[i] / total * waves * 6.28)
        end = min(lengths[i], total - lengths[i], half) / half
        cap = math.sqrt(max(0.12, 1 - (1 - end) ** 2))
        for side, sign in ((left, 1), (right, -1)):
            r = half * swell * cap + rng.uniform(-0.03, 0.03) * width
            side.append((x + nx * r * sign, y + ny * r * sign))
    return path(left + right[::-1])


_seed = 0


def brush(*points, w=LINE, fill=INK, boil=False):
    """One stroke. With `boil`, three redraws that the page flips between."""
    global _seed
    _seed += 1
    if not boil:
        return f'<path fill="{fill}" d="{outline(points, w, _seed)}"/>'
    frames = "".join(f'<path d="{outline(points, w, _seed * 100 + i)}"/>' for i in range(3))
    return f'<g class="boil" fill="{fill}">{frames}</g>'


def straight(*points, **kw):
    """Corner to corner, one stroke per side, so boxes keep their corners."""
    return "".join(brush(a, b, **kw) for a, b in zip(points, points[1:]))


def cut(*points, fill=PAPER, smooth=False, rough=1):
    """A shape cut from paper: straight facets and corners that are a bit off."""
    global _seed
    _seed += 1
    rng = random.Random(_seed)
    pts = resample(points, 46, closed=True) if smooth else points
    pts = [(x + rng.uniform(-rough, rough), y + rng.uniform(-rough, rough)) for x, y in pts]
    return f'<path fill="{fill}" d="{path(pts)}"/>'


def box(x, y, w, h, **kw):
    return cut((x, y), (x + w, y), (x + w, y + h), (x, y + h), **kw)


def disc(x, y, r, ry=None, n=26, **kw):
    ry = ry or r
    turn = [i / n * 2 * math.pi for i in range(n)]
    return cut(*[(x + r * math.cos(a), y + ry * math.sin(a)) for a in turn], **kw)


def ring(x, y, r, ry=None, w=LINE, **kw):
    ry = ry or r
    turn = [i / 10 * 2 * math.pi - 1.3 for i in range(11)]
    return brush(*[(x + r * math.cos(a), y + ry * math.sin(a)) for a in turn], w=w, **kw)


def text(x, y, s, size=30, weight=650, anchor="middle", fill=INK, extra=""):
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
            f'text-anchor="{anchor}" fill="{fill}" {extra}>{s}</text>')


def on(steps, body, cls="", delay=0.0):
    style = f' style="--d:{delay:.2f}s"' if delay else ""
    return f'<g class="s {cls}" data-on="{steps}"{style}>{body}</g>'


def go(steps, start, end, body, delay=0.0, stay=False):
    """Something that travels from start to end while its step is on."""
    (x1, y1), (x2, y2) = start, end
    return (f'<g class="s go{' stay' if stay else ''}" data-on="{steps}" style="--d:{delay:.2f}s;--x1:{x1}px;--y1:{y1}px;'
            f'--x2:{x2}px;--y2:{y2}px">{body}</g>')


def nod(steps, body, delay=0.0):
    """Always visible, swells a little when its step starts."""
    return f'<g class="nod" data-on="{steps}" style="--d:{delay:.2f}s">{body}</g>'


def at(x, y, body, turn=0, scale=1):
    return f'<g transform="translate({x} {y}) rotate({turn}) scale({scale})">{body}</g>'


def tick(x, y, size=1.0, w=LINE, fill=INK):
    return brush((x - 10 * size, y), (x - 3 * size, y + 8 * size), (x + 11 * size, y - 10 * size), w=w, fill=fill)


def cross(x, y, r=12, w=LINE, fill=RED):
    return brush((x - r, y - r), (x + r, y + r), w=w, fill=fill) + brush((x + r, y - r), (x - r, y + r), w=w, fill=fill)


def card(x, y, w, h, r=14, line=LINE, fill=PAPER, ink=INK):
    """Rounded box with one continuous pen line around it."""
    corners = ((x + w - r, y + r, -90), (x + w - r, y + h - r, 0), (x + r, y + h - r, 90), (x + r, y + r, 180))
    edge = []
    for cx, cy, start in corners:
        for k in range(5):
            angle = math.radians(start + k * 22.5)
            edge.append((cx + r * math.cos(angle), cy + r * math.sin(angle)))
    edge.append(edge[0])
    # points along the sides keep the curve from bulging between corners
    dense = []
    for a, b in zip(edge, edge[1:]):
        n = max(1, int(math.dist(a, b) / 24))
        dense += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n)]
    dense.append(edge[-1])
    return f'<path fill="{fill}" d="{path(edge)}"/>' + brush(*dense, w=line, fill=ink)


def wire(*points, head=True, fill=INK, w=LINE):
    """Straight connector with square turns and a small arrow head."""
    body = straight(*points, w=w, fill=fill)
    if head:
        (ax, ay), (bx, by) = points[-2:]
        d = math.dist((ax, ay), (bx, by))
        ux, uy = (bx - ax) / d, (by - ay) / d
        for side in (-1, 1):
            body += brush((bx - ux * 13 - uy * 9 * side, by - uy * 13 + ux * 9 * side), (bx, by), w=w, fill=fill)
    return body


def icon_person(x, y):
    return (ring(x, y - 11, 10, w=4) + brush((x - 19, y + 22), (x - 16, y + 9), (x, y + 4), (x + 16, y + 9), (x + 19, y + 22), w=4))


def icon_pay(x, y):
    return card(x - 22, y - 16, 44, 32, r=5, line=4) + brush((x - 21, y - 4), (x + 21, y - 4), w=5) + brush((x - 13, y + 7), (x - 2, y + 7), w=3.5)


def icon_db(x, y):
    b = ring(x, y - 15, 18, 7, w=4)
    for side in (-1, 1):
        b += brush((x + 18 * side, y - 14), (x + 18 * side, y + 15), w=4)
    for dy in (1, 15):
        b += brush((x - 18, y + dy), (x - 9, y + dy + 6), (x, y + dy + 7), (x + 9, y + dy + 6), (x + 18, y + dy), w=4)
    return b


def icon_screen(x, y):
    return card(x - 22, y - 17, 44, 34, r=5, line=4)


def icon_laptop(x, y):
    return card(x - 18, y - 17, 36, 26, r=4, line=4) + brush((x - 25, y + 16), (x + 25, y + 16), w=5)


def icon_cloud(x, y):
    return brush((x - 16, y + 14), (x - 25, y + 4), (x - 17, y - 6), (x - 8, y - 15), (x + 6, y - 15), (x + 13, y - 6),
                 (x + 24, y - 1), (x + 23, y + 11), (x + 14, y + 14), (x - 14, y + 14), w=4)


def node(x, y, w, h, icon, title, sub):
    """Card with an icon, a name and one line under it."""
    mid = y + h / 2
    return (card(x, y, w, h) + icon(x + 36, mid)
            + text(x + 70, mid - 3, title, 26, 700, "start") + text(x + 70, mid + 26, sub, 24, 450, "start", MUTED))


def svg(name, title, body, view="0 0 800 800"):
    (OUT / f"{name}.svg").write_text(
        f'<svg class="art" viewBox="{view}" role="img" aria-label="{title}">\n{body}\n</svg>\n'
    )


def letter():
    return card(-21, -15, 42, 30, r=4, line=4) + brush((-19, -12), (0, 3), (19, -12), w=3.5)


def note():
    return card(-16, -20, 32, 40, r=4, line=4) + brush((-8, -7), (8, -7), w=3.5) + brush((-8, 4), (4, 4), w=3.5)


def coin():
    return disc(0, 0, 17) + ring(0, 0, 17, w=4) + brush((0, -7), (0, 7), w=4)


def key():
    return (disc(-12, 0, 14) + ring(-12, 0, 11, w=4.5) + brush((0, 0), (26, 0), w=4.5)
            + brush((18, 1), (18, 10), w=4) + brush((26, 1), (26, 8), w=4))


def dot():
    return disc(0, 0, 9, fill=INK)


def oner():
    b = wire((240, 140), (296, 140)) + wire((560, 140), (504, 140))
    b += wire((298, 400), (242, 400)) + wire((560, 400), (504, 400))
    b += nod("1 5", node(4, 92, 236, 96, icon_person, "Student", "Next.js site"))
    b += nod("2", node(560, 92, 236, 96, icon_pay, "FreedomPay", "payments"), 0.7)
    b += nod("4", node(4, 352, 236, 96, icon_db, "PostgreSQL", "entitlements"), 0.8)
    b += nod("6", node(560, 352, 236, 96, icon_screen, "Kinescope", "DRM video"))
    b += on("1 2 3 4 5", brush((591, 393), (591, 408), w=4) + brush((601, 393), (601, 408), w=4))
    b += on("6", cut((590, 390), (605, 400), (590, 411), fill=INK, rough=0.3), "pop", 1.0)

    b += card(298, 30, 204, 480, line=5.5)
    b += text(400, 82, "ONER API", 30, 750) + brush((322, 106), (478, 106), w=3)
    rows = [("order", "1 2 3 4 5 6", 0.8), ("signature", "3 4 5 6", 0.9), ("amount", "3 4 5 6", 1.1),
            ("duplicate", "3 4 5 6", 1.3), ("access", "4 5 6", 0.2), ("owner", "5 6", 0.2)]
    for i, (name, steps, delay) in enumerate(rows):
        y = 152 + i * 62
        b += card(322, y - 14, 28, 28, r=5, line=3.5) + text(364, y + 8, name, 25, 550, "start")
        b += on(steps, tick(336, y, 0.85, 4.5), "pop", delay)

    b += go("1", (122, 140), (298, 140), note()) + go("1", (122, 140), (268, 140), note(), 1.4, stay=True)
    b += on("1", at(268, 140, cross(0, 0, 18, 6)), "pop", 2.4)
    b += go("2", (400, 140), (650, 140), coin())
    b += go("3", (670, 140), (502, 140), letter()) + go("3", (670, 140), (532, 140), letter(), 1.6, stay=True)
    b += on("3", at(532, 140, cross(0, 0, 18, 6)), "pop", 2.6)
    b += go("4", (400, 400), (122, 400), key()) + go("5", (298, 140), (122, 140), key())
    b += go("6", (670, 400), (502, 400), letter())
    svg("oner", "Diagram of the ONER backend: a student, FreedomPay, PostgreSQL and Kinescope connected to one API that ticks off its checks", b, "0 0 800 540")


# the first four are the prompt, worker A wrote up to Pip
TOKENS = ["Once", "upon", "a", "time", ",", "a", "little", "fox", "named", "Pip",
          "climbed", "the", "hill", "to", "see", "the", "moon", "."]


def failover():
    def worker(x, name, states, dead):
        b = card(x, 30, 320, 132)
        b += brush((x + 78, 66), (x + 78, 52), w=4) + disc(x + 78, 49, 5, fill=INK, n=12)
        b += card(x + 36, 66, 84, 70, r=12, line=4.5)
        eyes = disc(x + 62, 96, 5.5, fill=INK) + disc(x + 94, 96, 5.5, fill=INK)
        awake = eyes + brush((x + 66, 115), (x + 78, 120), (x + 90, 115), w=4)
        asleep = "".join(brush((x + d - 8, 95), (x + d, 99), (x + d + 8, 95), w=4) for d in (62, 94)) + brush((x + 70, 117), (x + 86, 117), w=4)
        ko = cross(x + 62, 96, 7, 4) + cross(x + 94, 96, 7, 4) + brush((x + 66, 120), (x + 78, 114), (x + 90, 120), w=4)
        b += on("1 2", awake) + on("3 4 5 6", ko) if dead else on("1 2 3", asleep) + on("4 5 6", awake)
        b += text(x + 146, 94, name, 29, 700, "start")
        for steps, label in states:
            b += on(steps, text(x + 146, 126, label, 25, 450, "start", RED if label.startswith("killed") else MUTED))
        return b

    b = wire((190, 162), (190, 262), (306, 262), head=False) + wire((494, 262), (610, 262), (610, 162), head=False)
    b += nod("2", worker(30, "Worker A", [("1", "ready"), ("2", "streaming"), ("3 4 5 6", "killed")], True))
    b += nod("4 5", worker(450, "Worker B", [("1 2 3", "standby"), ("4", "replaying"), ("5", "streaming"), ("6", "done")], False))
    b += on("3 4 5 6", card(168, 190, 44, 44, r=22, line=4, ink=RED) + cross(190, 212, 11, 5), "pop")
    b += nod("2 4 5", card(306, 226, 188, 72) + text(400, 272, "Router", 30, 700))

    b += text(30, 352, "Token log", 26, 700, "start") + text(152, 352, "about 1 KB", 24, 450, "start", MUTED)
    b += on("6", tick(566, 344, 1.1, 5.5) + text(770, 352, "SHA-256 match", 24, 650, "end"), "pop", 0.3)
    b += card(30, 370, 740, 174, r=12)
    for i in range(1, 6):
        b += brush((30 + i * 740 / 6, 374), (30 + i * 740 / 6, 540), w=2.5, fill="#CFCCC0")
    for i in (1, 2):
        b += brush((34, 370 + i * 58), (766, 370 + i * 58), w=2.5, fill="#CFCCC0")
    for i, token in enumerate(TOKENS):
        col, row = i % 6, i // 6
        x, y = 30 + col * 740 / 6, 370 + row * 58
        mid = x + 740 / 12
        if i < 4:
            b += on("1 2 3 4 5 6", text(mid, y + 38, token, 26, 500, fill=MUTED), "word", 0.2 + i * 0.12)
        elif i < 10:
            b += on("2 3 4 5 6", box(x + 7, y + 7, 740 / 6 - 14, 44, fill=TINT, rough=0.6) + text(mid, y + 38, token, 26, 600), "word", 0.3 + (i - 4) * 0.4)
            b += on("4", card(x + 7, y + 7, 740 / 6 - 14, 44, r=6, line=4, fill="none"), "pop", 0.3 + (i - 4) * 0.25)
        else:
            b += on("5 6", box(x + 7, y + 7, 740 / 6 - 14, 44, fill=INK, rough=0.6) + text(mid, y + 38, token, 26, 600, fill=PAPER), "word", 0.3 + (i - 10) * 0.34)

    b += "".join(go("2", (190, 170), (190, 262), dot(), i * 0.45) + go("2", (190, 262), (306, 262), dot(), 0.9 + i * 0.45) for i in range(4))
    b += "".join(go("4", (494, 262), (610, 262), dot(), i * 0.3) + go("4", (610, 262), (610, 170), dot(), 0.9 + i * 0.3) for i in range(5))
    b += "".join(go("5", (610, 170), (610, 262), dot(), i * 0.45) + go("5", (610, 262), (494, 262), dot(), 0.9 + i * 0.45) for i in range(4))
    svg("failover", "Diagram of two workers joined to a router, with the token log as a grid of words below", b, "0 0 800 570")


def thinkcoder():
    b = wire((306, 78), (262, 78)) + wire((494, 78), (538, 78))
    b += nod("2", node(14, 30, 246, 96, icon_laptop, "Local Qwen", "free, first"), 1.2)
    b += nod("4", node(540, 30, 246, 96, icon_cloud, "Gemini", "paid, retry"), 1.2)
    b += nod("2 4", card(306, 38, 188, 80) + text(400, 88, "LiteLLM", 30, 700))

    b += card(14, 190, 772, 332, r=18, line=3.5, fill="none") + text(176, 232, "LangGraph", 27, 700, "start")
    b += text(760, 232, "one session per problem", 24, 450, "end", MUTED)
    b += wire((400, 118), (400, 158), (132, 158), (132, 258))
    b += wire((224, 356), (298, 356)) + wire((500, 356), (574, 356))

    b += nod("2 4", card(40, 260, 184, 192)) + text(132, 300, "Write", 28, 700)
    b += on("1", at(132, 378, note(), scale=1.5), "pop", 0.9)
    for i, (indent, width) in enumerate(((0, 84), (20, 92), (20, 60), (0, 70))):
        line = brush((72 + indent, 334 + i * 28), (72 + indent + width, 334 + i * 28), w=5)
        b += on("2 3 4 5", line, "word", 1.8 + i * 0.2)
    b += on("3", brush((72, 430), (94, 425), (116, 431), (142, 426), w=4.5, fill=RED), "wipe", 2.0)

    b += nod("3", card(300, 260, 200, 192), 0.8) + text(400, 300, "Check", 28, 700)
    for i, name in enumerate(("syntax", "complete", "matches")):
        y = 338 + i * 40
        b += card(322, y - 13, 26, 26, r=5, line=3.5) + text(364, y + 8, name, 25, 550, "start")
        b += on("3", tick(335, y, 0.8, 4.5) if i < 2 else cross(335, y, 8, 5), "pop", 1.0 + i * 0.35)

    b += nod("5", card(576, 260, 184, 192), 0.9) + text(668, 300, "Save", 28, 700)
    for i in range(3):
        b += card(606, 326 + i * 38, 124, 28, r=6, line=3.5) if i < 2 else on("5", card(606, 402, 124, 28, r=6, line=3.5, fill=INK), "pop", 1.2)

    b += on("4", wire((400, 452), (400, 496), (132, 496), (132, 456), fill=RED, w=5) + text(266, 486, "retry", 25, 650, fill=RED), "pop")

    b += go("1", (-20, 356), (132, 378), note())
    b += go("2", (132, 258), (132, 158), dot()) + go("2", (132, 158), (400, 158), dot(), 0.5) + go("2", (306, 78), (262, 78), dot(), 1.1)
    b += go("3", (132, 356), (400, 356), note())
    b += go("4", (132, 158), (400, 158), dot(), 0.6) + go("4", (494, 78), (538, 78), dot(), 1.2)
    # the stronger model's answer is saved as is, only the first answer is checked
    b += go("5", (132, 440), (668, 440), note())
    svg("thinkcoder", "Diagram of a LangGraph pipeline that writes code through LiteLLM, checks it, retries on a stronger model and saves the answer", b, "0 0 800 540")


# test patients each model got wrong, by index, from the notebook run
WRONG = {
    2: {1, 10, 14, 17, 18, 43, 52, 59},
    3: {1, 17, 18, 43, 52, 59},
    4: {6, 7, 8, 10, 13, 17, 43, 47, 59},
}
HEART = (270, 204)


def heart_curve(t, s):
    x = 16 * math.sin(t) ** 3
    y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
    return HEART[0] + x * s, HEART[1] - y * s


def heart_spots(count):
    """Hex grid spots inside the heart, the `count` that sit deepest."""
    edge = [heart_curve(i / 200 * 2 * math.pi, 12) for i in range(200)]

    def inside(x, y):
        hit = False
        for (x1, y1), (x2, y2) in zip(edge, edge[1:] + edge[:1]):
            if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
                hit = not hit
        return hit

    gap = 36
    spots = [
        (HEART[0] + (c + (r % 2) / 2) * gap, 62 + r * gap * 0.866)
        for r in range(12) for c in range(-7, 8)
    ]
    spots = [p for p in spots if inside(*p)]
    spots.sort(key=lambda p: (-round(min(math.dist(p, e) for e in edge), 3), p))
    return sorted(spots[:count], key=lambda p: (p[1], p[0]))


def heart():
    turn = [i / 120 * 2 * math.pi for i in range(120)]
    b = cut(*[heart_curve(t, 13.4) for t in turn], rough=0)
    rim = [heart_curve(0.03 + i / 60 * 6.22, 13.4) for i in range(61)]
    b += brush(*rim, w=5)

    spots = heart_spots(60)
    assert len(spots) == 60, len(spots)
    for i, (x, y) in enumerate(spots):
        b += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="10.5" fill="#D6D3C7"/>'
        delay = 0.2 + i * 0.015
        b += on("2 3 4 5", f'<circle cx="{x:.0f}" cy="{y:.0f}" r="10.5" fill="{INK}"/>', delay=delay)
        bad = [step for step, wrong in WRONG.items() if i in wrong]
        if 3 in bad:
            bad.append(5)
        if bad:
            mark = f'<circle cx="{x:.0f}" cy="{y:.0f}" r="13" fill="{RED}"/>' + cross(x, y, 4.5, 3, PAPER)
            b += on(" ".join(map(str, bad)), mark, "pop", delay + 0.5)

    scores = (("1", "60", "patients held out", ""), ("2", "52", "of 60 right", "Logistic, C=1"), ("3", "54", "of 60 right", "Logistic, C=0.1"),
              ("4", "51", "of 60 right", "XGBoost"), ("5", "54", "of 60 right", "best on test"))
    for steps, score, label, model in scores:
        b += on(steps, text(536, 196, score, 104, 750, "start") + text(540, 238, label, 27, 500, "start")
                + text(540, 276, model, 27, 700, "start"), delay=1.0 if model else 0)

    # slope chart, train accuracy on the left and test accuracy on the right
    left, right = 130, 400

    def y(pct):
        return 690 - (pct - 84) * 14

    b += text(left, 430, "train", 25, 500, fill=MUTED) + text(right, 430, "test", 25, 500, fill=MUTED)
    b += brush((left, 446), (left, 704), w=2.5) + brush((right, 446), (right, 704), w=2.5)
    rows = [
        (2, "Logistic, C=1", 86.9, 86.7, "#8A8880", -4, -1),
        (3, "Logistic, C=0.1", 86.1, 90.0, INK, 14, 0),
        (4, "XGBoost", 100.0, 85.0, RED, 0, 8),
    ]
    for step, name, train, test, color, dy1, dy2 in rows:
        steps = " ".join(str(n) for n in range(step, 6))
        a, z = (left, y(train)), (right, y(test))
        mark = "".join(f'<circle cx="{px}" cy="{py:.0f}" r="8" fill="{color}" stroke="{TINT}" stroke-width="2.5"/>' for px, py in (a, z))
        line = brush(a, ((left + right) / 2, (a[1] + z[1]) / 2), z, w=5, fill=color)
        b += on(steps, line + mark, "wipe", 0.8)
        b += on(steps, text(left - 20, round(a[1] + 9 + dy1), f"{train:.1f}%", 25, 550, "end"), delay=0.8)
        b += on(steps, text(right + 22, round(z[1] + 9 + dy2), f"{name}, {test:.1f}%", 26, 650, "start"), delay=1.5)
    svg("heart", "Drawing of a heart made of 60 test patients, above a chart of train and test accuracy for three models", b, "0 0 800 724")


def face_parts(mouth):
    b = disc(250, 372, 34, n=22) + disc(550, 372, 34, n=22)
    b += cut((258, 330), (270, 270), (320, 226), (400, 212), (480, 226), (530, 270), (544, 340), (538, 420), (506, 482), (450, 520), (400, 528), (346, 518), (292, 480), (262, 420))
    b += cut((248, 366), (238, 300), (262, 240), (312, 200), (372, 178), (440, 180), (502, 204), (546, 250), (562, 306), (554, 366), (528, 350), (520, 300), (496, 268), (440, 296), (366, 300), (310, 282), (284, 312), (276, 356), fill=INK, rough=1)
    b += brush((254, 350), (252, 286), (300, 214), (396, 186), (494, 210), (550, 286), (546, 350), w=26, boil=True)
    b += brush((404, 190), (396, 154), (432, 128), w=22, boil=True)
    b += brush((264, 360), (268, 430), (306, 490), (356, 520), (404, 528), (456, 518), (502, 486), (534, 430), (540, 358), w=7, boil=True)
    b += '<g class="brows">' + brush((308, 346), (336, 336), (364, 346), w=6) + brush((438, 346), (466, 336), (494, 346), w=6) + "</g>"
    b += '<g class="eyes">'
    for x in (336, 466):
        b += f'<g class="pupil">{disc(x, 392, 17, 20, n=24, fill=INK, rough=1)}<circle cx="{x + 6}" cy="384" r="5" fill="{PAPER}"/></g>'
    b += "</g>"
    b += brush((404, 404), (414, 428), (400, 434), w=5)
    b += mouth
    return b


def face():
    smile = '<g class="smile">' + brush((358, 462), (400, 484), (446, 460), w=7, boil=True) + "</g>"
    gasp = '<g class="oh">' + disc(402, 474, 18, 22, fill=INK, n=24) + "</g>"
    shoulders = cut((104, 800), (118, 716), (160, 640), (240, 596), (344, 574), (400, 600), (456, 574), (560, 596), (640, 640), (682, 716), (696, 800), fill=INK)
    neck = cut((352, 500), (448, 500), (452, 592), (400, 622), (348, 592))
    laptop = box(196, 610, 408, 200, rough=1.5) + straight((196, 800), (196, 610), (604, 612), (604, 800), w=8, boil=True)
    laptop += brush((352, 676), (382, 704), (352, 734), w=10, fill=RED) + '<g class="cursor">' + brush((404, 738), (456, 738), w=10, fill=RED) + "</g>"
    hands = ""
    for side in (-1, 1):
        x = lambda d: 400 + side * d
        hands += disc(x(214), 752, 38, 46, n=24)
        hands += "".join(brush((x(226 - i * 4), 716 + i * 24), (x(196), 716 + i * 24), (x(184), 722 + i * 24), w=6) for i in range(4))
    svg("face", "Ink drawing of Bekzat behind a laptop", shoulders + neck + face_parts(smile + gasp) + laptop + hands, "59 118 682 682")
    svg("face_404", "Ink drawing of Bekzat looking surprised", face_parts(disc(402, 474, 18, 22, fill=INK, n=24)), "190 110 420 450")


def duck():
    b = cut((150, 560), (176, 500), (250, 470), (330, 470), (372, 420), (352, 350), (376, 284), (440, 254), (506, 274), (540, 330), (532, 396), (566, 470), (590, 540), (572, 620), (500, 672), (390, 690), (270, 676), (190, 630))
    b += brush((152, 552), (220, 536), (290, 478), (350, 462), (372, 410), (356, 346), (382, 284), (444, 256), (508, 276), (538, 330), (530, 392), (572, 468), (588, 548), (566, 626), (494, 674), (384, 690), (266, 674), (190, 628), (152, 556), w=9)
    b += cut((530, 328), (622, 344), (640, 366), (534, 378), fill=RED) + brush((532, 354), (580, 358), (636, 360), w=5)
    b += disc(470, 326, 13, fill=INK, n=22)
    b += brush((280, 560), (330, 612), (420, 614), (478, 552), w=8) + brush((316, 552), (350, 580), (412, 580), w=7)
    b += brush((96, 722), (170, 706), (244, 722), (318, 706), (392, 722), (466, 706), (540, 722), (614, 706), (700, 720), w=7)
    b += box(86, 92, 252, 184) + straight((86, 92), (338, 94), (336, 276), (290, 276), (310, 318), (248, 276), (88, 274), (86, 92), w=7)
    b += brush((118, 230), (166, 190), (206, 214), (254, 150), (302, 128), w=7)
    svg("duck", "Ink drawing of a duck with a rising chart in its speech bubble", b)


def novel():
    b = box(96, 130, 608, 520, rough=1.5) + straight((96, 130), (704, 132), (702, 650), (98, 648), (96, 130), w=9)
    b += disc(560, 246, 52, fill=RED)
    b += brush((110, 400), (206, 300), (280, 372), (370, 270), (452, 360), w=7)
    b += cut((454, 500), (470, 430), (530, 400), (590, 430), (612, 500), fill=INK)
    b += disc(532, 344, 54) + ring(532, 344, 54, w=6)
    b += brush((482, 336), (496, 296), (546, 288), (584, 326), w=24)
    b += disc(514, 350, 7, fill=INK, n=8) + disc(552, 350, 7, fill=INK, n=8) + brush((520, 374), (534, 380), (548, 372), w=5)
    b += box(130, 486, 540, 130) + straight((130, 486), (670, 487), (669, 616), (131, 615), (130, 486), w=7)
    b += brush((166, 530), (330, 532), (520, 528), w=7) + brush((166, 574), (300, 575), (400, 572), w=7)
    b += cut((606, 560), (642, 560), (624, 590), fill=RED, rough=1)
    svg("novel", "Ink drawing of a visual novel screen with a character and a dialogue box", b)


OUT.mkdir(exist_ok=True)
for draw in (oner, failover, thinkcoder, heart, face, duck, novel):
    draw()
