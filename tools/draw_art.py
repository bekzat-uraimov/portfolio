"""Draws the illustrations into templates/art/: brush portraits and awards, and
project diagrams built from thick paper blocks.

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
LINE = 2.6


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


def stroke(w, fill):
    return f'fill="none" stroke="{fill}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"'


def pen(*points, w=LINE, fill=INK):
    """A fine, exact line for the diagrams."""
    pts = points if len(points) == 2 else resample(points, 6)
    return f'<path {stroke(w, fill)} d="{path(pts)[:-1]}"/>'


def spot(x, y, r, fill=INK):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"/>'


def plate(x, y, w, h, r=4, fill=INK):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{fill}"/>'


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


def ring(x, y, r, ry=None, w=LINE, fill=INK):
    return f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{ry or r}" {stroke(w, fill)}/>'


def text(x, y, s, size=30, weight=400, anchor="middle", fill=INK, extra=""):
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
            f'text-anchor="{anchor}" fill="{fill}" {extra}>{s}</text>')


def on(steps, body, cls="", delay=0.0):
    if not steps:  # a still drawing
        return body
    style = f' style="--d:{delay:.2f}s"' if delay else ""
    return f'<g class="s {cls}" data-on="{steps}"{style}>{body}</g>'


def go(steps, start, end, body, delay=0.0, stay=False):
    """Something that travels from start to end while its step is on."""
    (x1, y1), (x2, y2) = start, end
    return (f'<g class="s go{' stay' if stay else ''}" data-on="{steps}" style="--d:{delay:.2f}s;--x1:{x1}px;--y1:{y1}px;'
            f'--x2:{x2}px;--y2:{y2}px">{body}</g>')


def at(x, y, body, turn=0, scale=1):
    return f'<g transform="translate({x} {y}) rotate({turn}) scale({scale})">{body}</g>'


def tick(x, y, size=1.0, w=LINE, fill=INK):
    return pen((x - 10 * size, y), (x - 3 * size, y + 8 * size), (x + 11 * size, y - 10 * size), w=w, fill=fill)


def cross(x, y, r=12, w=LINE, fill=RED):
    return pen((x - r, y - r), (x + r, y + r), w=w, fill=fill) + pen((x + r, y - r), (x - r, y + r), w=w, fill=fill)


# ---------- depth: thick paper blocks on the card, lit from above ----------
# gradients and blurs live in each drawing, since a hidden panel would take shared ones with it
_name = ""
EDGE = "#CBC7B8"   # the side of a paper block
GROOVE = "#D5D1C3"


def defs():
    def grad(key, top, bottom, kind="linear", at='x1="0" y1="0" x2="0" y2="1"'):
        return (f'<{kind}Gradient id="{_name}-{key}" {at}><stop offset="0" stop-color="{top}"/>'
                f'<stop offset="1" stop-color="{bottom}"/></{kind}Gradient>')
    ball = 'cx=".36" cy=".3" r=".75"'
    return ("<defs>" + grad("paper", "#FFFFFF", "#F6F4EC") + grad("ink", "#33332F", "#1A1A18")
            + grad("ball", "#6A6A64", INK, "radial", ball) + grad("redball", "#F0716B", "#BE221E", "radial", ball)
            + grad("redface", "#E2453F", "#CB2A25")
            + f'<filter id="{_name}-blur" x="-30%" y="-40%" width="160%" height="200%"><feGaussianBlur stdDeviation="9"/></filter></defs>')


def use(key):
    return f"url(#{_name}-{key})"


TONES = {"paper": (EDGE, "#FFFFFF"), "ink": ("#050505", "#4D4D47"), "redface": ("#8E1714", "#F08A84")}


def slab(x, y, w, h, body="", r=14, deep=8, tone="paper", shadow=True):
    """A block with a thick side and a shadow. `body` is printed on its face.

    Only the face moves when a block lifts, so more of the side shows under it."""
    side, rim = TONES[tone]
    out = ""
    if shadow:
        out += f'<rect class="shade" x="{x + 6:.1f}" y="{y + 16:.1f}" width="{w - 12:.1f}" height="{h:.1f}" rx="{r}" fill="#6F6850" opacity=".34" filter="{use("blur")}"/>'
    out += f'<rect x="{x:.1f}" y="{y + deep + 4:.1f}" width="{w:.1f}" height="{h - 4:.1f}" rx="{r}" fill="{side}"/>'
    face = (f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{use(tone)}"/>'
            f'<rect x="{x + .8:.1f}" y="{y + .8:.1f}" width="{w - 1.6:.1f}" height="{h - 1.6:.1f}" rx="{r - .8}" fill="none" stroke="{rim}" stroke-width="1.6"/>')
    return out + f'<g class="face">{face}{body}</g>'


def lift(steps, body, delay=0.0):
    """Always visible, stands up while one of its steps is on."""
    if not steps:
        return body
    return f'<g class="lift" data-on="{steps}" style="--d:{delay:.2f}s">{body}</g>'


def sink(steps, body):
    """Pushed down into the card while one of its steps is on."""
    return f'<g class="sink" data-on="{steps}">{body}</g>'


def well(x, y, w, h, r=6, fill="#E3E0D4", edge="#C2BEAE"):
    """A recess: the top edge is in shadow."""
    return (f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{edge}"/>'
            f'<rect x="{x:.1f}" y="{y + 3:.1f}" width="{w:.1f}" height="{h - 3:.1f}" rx="{r}" fill="{fill}"/>')


def groove(*points, head=True, fill=GROOVE, mark="#8B8778"):
    """A track cut into the card, with a chevron in the middle of its last stretch."""
    line = "M" + "L".join(f"{x} {y}" for x, y in points)
    out = "" if fill != GROOVE else f'<path transform="translate(0 2)" {stroke(9, "#F9F7F0")} d="{line}"/>'
    out += f'<path {stroke(9, fill)} d="{line}"/>'
    if head:
        (ax, ay), (bx, by) = points[-2:]
        d = math.dist((ax, ay), (bx, by))
        ux, uy, mx, my = (bx - ax) / d, (by - ay) / d, (ax + bx) / 2, (ay + by) / 2
        l, r = [(mx - ux * 4 - uy * 7 * k, my - uy * 4 + ux * 7 * k) for k in (-1, 1)]
        out += f'<path {stroke(2.6, mark)} d="M{l[0]:.1f} {l[1]:.1f}L{mx + ux * 4:.1f} {my + uy * 4:.1f}L{r[0]:.1f} {r[1]:.1f}"/>'
    return out


def ball(x=0, y=0, r=9, key="ball"):
    return f'<ellipse cx="{x:.1f}" cy="{y + r * .75:.1f}" rx="{r * .95:.1f}" ry="{r * .6:.1f}" fill="#4A4535" opacity=".28"/><circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{use(key)}"/>'


def chip(icon, tone="paper"):
    """A small tile that carries an icon along a track."""
    return (f'<rect x="-22" y="-10" width="44" height="38" rx="10" fill="#4A4535" opacity=".2"/>'
            + slab(-25, -23, 50, 42, icon, r=9, deep=5, tone=tone, shadow=False))


def shape(x, y, d, w=2.3):
    return f'<path transform="translate({x} {y})" {stroke(w, INK)} d="{d}"/>'


def icon_person(x, y):
    return ring(x, y - 11, 10, w=2.3) + shape(x, y, "M-20 21C-20 8-11 4 0 4S20 8 20 21")


def frame(x, y, w, h, r=6):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" {stroke(2.3, INK)}/>'


def icon_pay(x, y):
    return frame(x - 23, y - 17, 46, 34) + shape(x, y, "M-23-6H23M-13 7H-3")


def icon_db(x, y):
    return shape(x, y, "M-18-15C-18-25 18-25 18-15S-18-5-18-15V15C-18 25 18 25 18 15V-15M-18 0C-18 10 18 10 18 0")


def icon_screen(x, y):
    return frame(x - 23, y - 17, 46, 34)


def icon_laptop(x, y):
    return frame(x - 18, y - 18, 36, 27, 5) + shape(x, y, "M-26 17H26")


def icon_cloud(x, y):
    return shape(x, y, "M-14 15H13A10 10 0 0 0 15-5A15 15 0 0 0-13-8A12 12 0 0 0-14 15Z")


def node(steps, x, y, w, h, icon, title, sub, delay=0.0, extra=""):
    """Block with an icon, a name and one line under it."""
    mid = y + h / 2
    return lift(steps, slab(x, y, w, h, icon(x + 38, mid) + text(x + 72, mid - 3, title, 26, 400, "start")
                            + text(x + 72, mid + 25, sub, 23, 400, "start", MUTED) + extra), delay)


def checks(x, y, rows, gap, dark=False):
    """Rows of a recessed box and a name. `rows` is name, steps, delay, mark."""
    out = ""
    for i, (name, steps, delay, good) in enumerate(rows):
        cy = y + i * gap
        out += well(x, cy - 15, 30, 30, 7, *(("#0E0E0D", "#000000") if dark else ()))
        out += text(x + 44, cy + 8, name, 25, 400, "start", PAPER if dark else INK)
        ink = PAPER if dark else INK
        out += on(steps, tick(x + 15, cy + 1, 0.85, 3, ink) if good else cross(x + 15, cy + 1, 7, 3), "pop", delay)
    return out


def begin(name):
    global _name
    _name = name
    return defs()


def svg(name, title, body, view="0 0 800 800"):
    (OUT / f"{name}.svg").write_text(
        f'<svg class="art" viewBox="{view}" role="img" aria-label="{title}">\n{body}\n</svg>\n'
    )


def note():
    return chip(pen((-11, -9), (11, -9), w=2.6) + pen((-11, -1), (6, -1), w=2.6) + pen((-11, 7), (10, 7), w=2.6))


def turned_away(x, y, side=1):
    """A tile that got refused, with a red cross on its corner."""
    return at(x, y, note()) + at(x + 18 * side, y - 24, ball(0, 0, 13, "redball") + cross(0, 0, 4.6, 2.6, PAPER))


def oner():
    b = begin("oner")
    b += groove((236, 130), (300, 130), head=False) + groove((564, 130), (500, 130), head=False)
    b += groove((300, 390), (236, 390)) + groove((564, 390), (500, 390))
    # a repeat click and a repeat webhook get no further than this
    b += turned_away(268, 130) + turned_away(532, 130, -1)
    b += node("", 8, 82, 230, 96, icon_person, "Student", "Next.js site")
    b += node("", 562, 82, 230, 96, icon_pay, "FreedomPay", "payments")
    b += node("", 8, 342, 230, 96, icon_db, "PostgreSQL", "entitlements")
    play = f'<path fill="{INK}" d="M594 380L609 390L594 400Z"/>'
    b += node("", 562, 342, 230, 96, icon_screen, "Kinescope", "DRM video", extra=play)
    names = ("order", "signature", "amount", "duplicate", "access", "owner")
    face = text(400, 74, "ONER API", 29, 400, fill=PAPER) + checks(324, 134, [(name, "", 0, True) for name in names], 58, dark=True)
    b += slab(300, 24, 200, 446, face, r=20, deep=14, tone="ink")
    svg("oner", "Diagram of the ONER backend: a student, FreedomPay, PostgreSQL and Kinescope connected to one API with six checks. A repeated click and a repeated webhook are turned away", b, "0 0 800 510")


# the first four are the prompt, worker A wrote up to Pip
TOKENS = ["Once", "upon", "a", "time", ",", "a", "little", "fox", "named", "Pip",
          "climbed", "the", "hill", "to", "see", "the", "moon", "."]


def failover():
    def worker(x, name, states, dead, steps):
        # the head is a little screen
        hx, hy = x + 32, 56
        head = f'<rect x="{hx}" y="{hy}" width="84" height="70" rx="16" fill="{use("ink")}"/>'
        cx, cy = hx + 42, hy + 32
        eyes = spot(cx - 16, cy, 5.5, PAPER) + spot(cx + 16, cy, 5.5, PAPER)
        awake = eyes + pen((cx - 11, cy + 16), (cx, cy + 21), (cx + 11, cy + 16), w=2.6, fill=PAPER)
        asleep = "".join(pen((cx + d - 7, cy), (cx + d, cy + 4), (cx + d + 7, cy), w=2.6, fill="#A9A698") for d in (-16, 16))
        red = "#FF6A63"
        ko = cross(cx - 16, cy, 6, 2.8, red) + cross(cx + 16, cy, 6, 2.8, red) + pen((cx - 9, cy + 19), (cx + 9, cy + 19), w=2.6, fill=red)
        body = head + (on("1 2", awake) + on("3 4 5 6", ko) if dead else on("1 2 3", asleep) + on("4 5 6", awake))
        body += text(x + 138, 90, name, 28, 400, "start")
        for when, label in states:
            body += on(when, text(x + 138, 120, label, 24, 400, "start", "#B3221E" if label == "killed" else MUTED))
        block = lift(steps, slab(x, 28, 316, 126, body, r=18, deep=10))
        return sink("3 4 5 6", block) if dead else block

    b = begin("failover")
    b += groove((188, 150), (188, 254), (306, 254), head=False) + groove((494, 254), (612, 254), (612, 150), head=False)
    b += worker(30, "Worker A", [("1", "ready"), ("2", "streaming"), ("3 4 5 6", "killed")], True, "2")
    b += worker(454, "Worker B", [("1 2 3", "standby"), ("4", "replaying"), ("5", "streaming"), ("6", "done")], False, "4 5")
    b += on("3 4 5 6", at(188, 212, ball(0, 0, 17, "redball") + cross(0, 0, 6, 3, PAPER)), "pop", 0.3)

    # tokens are tiles in a tray
    b += text(30, 348, "Token log", 26, 400, "start") + text(152, 348, "about 1 KB", 24, 400, "start", MUTED)
    b += on("6", tick(566, 340, 1.1, 3.4) + text(770, 348, "SHA-256 match", 24, 400, "end"), "pop", 0.3)
    b += well(22, 368, 756, 198, 20)
    wide, tall, step = 113, 46, 122
    for i, token in enumerate(TOKENS):
        x, y = 38 + (i % 6) * step, 384 + (i // 6) * 58
        mine = i >= 10
        tile = slab(x, y, wide, tall, text(x + wide / 2, y + 31, token, 25, 400, fill=PAPER if mine else MUTED if i < 4 else INK),
                    r=10, deep=5, tone="ink" if mine else "paper", shadow=False)
        if i < 4:
            b += f'<g class="hop" data-on="4" style="--d:{0.4 + i * 0.16:.2f}s">' + on("1 2 3 4 5 6", tile, "word", 0.2 + i * 0.12) + "</g>"
        elif i < 10:
            b += f'<g class="hop" data-on="4" style="--d:{0.4 + i * 0.16:.2f}s">' + on("2 3 4 5 6", tile, "word", 0.5 + (i - 4) * 0.4) + "</g>"
        else:
            b += on("5 6", tile, "word", 0.5 + (i - 10) * 0.34)

    def stream(steps, a, corner, z, count, gap):
        return "".join(go(steps, a, corner, ball(), i * gap) + go(steps, corner, z, ball(), 0.9 + i * gap) for i in range(count))

    b += stream("2", (188, 160), (188, 254), (320, 254), 4, 0.45)
    b += stream("4", (480, 254), (612, 254), (612, 160), 5, 0.3)
    b += stream("5", (612, 160), (612, 254), (480, 254), 4, 0.45)
    b += lift("2 4 5", slab(306, 218, 188, 72, text(400, 264, "Router", 30, 400, fill=PAPER), r=18, deep=10, tone="ink"))
    svg("failover", "Diagram of two workers joined to a router, with the token log as a tray of word tiles below", b, "0 0 800 590")


def thinkcoder():
    b = begin("thinkcoder")
    b += groove((310, 74), (256, 74)) + groove((490, 74), (544, 74))
    b += well(10, 176, 780, 338, 24, "#E1DED1")
    b += text(400, 217, "LangGraph, one session per problem", 24, 400, fill=MUTED)
    b += groove((400, 116), (400, 146), (134, 146), (134, 244), head=False)
    b += groove((224, 350), (304, 350)) + groove((496, 350), (576, 350))

    def red_retry(body):
        return on("4", body, "pop")

    b += red_retry(groove((400, 440), (400, 486), (134, 486), (134, 440), fill="#E9A5A0", mark=RED, head=False)
                   + text(267, 474, "retry", 25, 400, fill="#B3221E"))
    b += go("1", (-30, 350), (134, 350), note())
    b += go("2", (134, 240), (134, 146), ball()) + go("2", (134, 146), (400, 146), ball(), 0.5) + go("2", (306, 74), (256, 74), ball(), 1.1)
    b += go("3", (170, 350), (360, 350), note())
    b += go("4", (400, 486), (134, 486), ball(0, 0, 9, "redball")) + go("4", (134, 146), (400, 146), ball(), 0.6) + go("4", (494, 74), (544, 74), ball(), 1.2)
    # the stronger model's answer is saved as is, only the first answer is checked
    b += go("5", (134, 350), (666, 350), note())

    b += node("2", 14, 26, 240, 96, icon_laptop, "Local Qwen", "free, first", 1.2)
    b += node("4", 546, 26, 240, 96, icon_cloud, "Gemini", "paid, retry", 1.2)
    b += lift("2 4", slab(306, 34, 188, 80, text(400, 84, "LiteLLM", 30, 400, fill=PAPER), r=18, deep=10, tone="ink"))

    write = text(134, 286, "Write", 28, 400) + on("1", at(134, 360, note(), scale=1.3), "pop", 0.9)
    for i, (indent, width) in enumerate(((0, 84), (20, 92), (20, 60), (0, 70))):
        write += on("2 3 4 5", pen((74 + indent, 322 + i * 26), (74 + indent + width, 322 + i * 26), w=5), "word", 1.8 + i * 0.2)
    write += on("3", pen((74, 416), (96, 411), (118, 417), (144, 412), w=3, fill=RED), "wipe", 2.0)
    b += lift("2 4", slab(44, 246, 180, 188, write, r=16, deep=10))

    rows = [("syntax", "3", 1.0, True), ("complete", "3", 1.35, True), ("matches", "3", 1.7, False)]
    b += lift("3", slab(304, 246, 192, 188, text(400, 286, "Check", 28, 400) + checks(324, 324, rows, 40), r=16, deep=10), 0.8)

    save = text(666, 286, "Save", 28, 400)
    for i in range(3):
        save += well(606, 306 + i * 40, 120, 30, 7)
        if i < 2:
            save += f'<rect x="610" y="{311 + i * 40}" width="112" height="22" rx="5" fill="#FFFFFF"/>'
    save += on("5", f'<rect x="610" y="391" width="112" height="22" rx="5" fill="{use("ink")}"/>', "pop", 1.2)
    b += lift("5", slab(576, 246, 180, 188, save, r=16, deep=10), 0.9)

    svg("thinkcoder", "Diagram of a LangGraph pipeline that writes code through LiteLLM, checks it, retries on a stronger model and saves the answer", b, "0 0 800 534")


def text2sql():
    b = begin("text2sql")
    b += groove((190, 100), (190, 178), head=False) + groove((330, 226), (520, 226), head=False)
    b += groove((690, 298), (690, 342), (110, 342), (110, 300), fill="#E9A5A0", head=False)
    b += text(526, 328, "error, one retry", 24, 400, fill="#B3221E")
    b += at(425, 226, note())
    b += slab(24, 24, 752, 76, text(56, 71, "Which customers never placed an order?", 28, 400, "start"), r=18, deep=8)

    # the adapter is its own tile, because LoRA trains a small part and leaves the model alone
    model = text(56, 218, "Qwen2.5-Coder", 28, 400, "start", PAPER) + text(56, 250, "0.5B, open model", 23, 400, "start", "#B0AEA5")
    b += slab(24, 168, 306, 116, model, r=18, deep=12, tone="ink")
    b += slab(236, 258, 126, 48, text(299, 290, "LoRA", 25, 400, fill=PAPER), r=12, deep=7, tone="redface")
    b += node("", 520, 168, 256, 116, icon_db, "SQLite", "read-only")

    # test accuracy as bars lying in two tracks, 0 to 100
    for i, (name, score, tone) in enumerate((("Prompt only", 50.0, "paper"), ("Fine-tuned, one retry", 60.3, "ink"))):
        y = 404 + i * 76
        b += text(24, y - 8, name, 24, 400, "start", MUTED) + text(776, y - 8, f"{score}%", 26, 400, "end")
        b += well(24, y, 752, 32, 16) + slab(28, y + 3, 744 * score / 100, 22, r=11, deep=4, tone=tone, shadow=False)
    svg("text2sql", "Diagram of a question going to a fine-tuned model, its SQL running on a read-only database with one retry, and two bars: 50.0% correct with prompting only, 60.3% fine-tuned", b, "0 0 800 528")


# the 60 test patients XGBoost got wrong, by index, from the notebook run
WRONG = {6, 7, 8, 10, 13, 17, 43, 47, 59}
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
    """Beads in a heart-shaped tray, one per test patient, red where XGBoost was wrong."""
    b = begin("heart")
    turn = [i / 120 * 2 * math.pi for i in range(120)]
    rim = path([heart_curve(t, 13.6) for t in turn])
    b += f'<path fill="#F9F7F0" transform="translate(0 4)" d="{rim}"/><path fill="#BDB9A8" d="{rim}"/>'
    b += f'<path fill="#DDD9CB" d="{path([(x, y + 5) for x, y in (heart_curve(t, 13.3) for t in turn)])}"/>'
    spots = heart_spots(60)
    assert len(spots) == 60, len(spots)
    for i, (x, y) in enumerate(spots):
        b += ball(x, y, 13, "redball" if i in WRONG else "ball")
    svg("heart", "A heart-shaped tray holding 60 beads, one per test patient, 9 of them red", b, "0 -66 540 540")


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
# each drawing has its own seed, so editing one never redraws another
for draw, seed in ((oner, 0), (failover, 0), (thinkcoder, 0), (text2sql, 0), (heart, 0), (face, 263), (duck, 308), (novel, 325)):
    _seed = seed
    draw()
