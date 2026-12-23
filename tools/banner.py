"""Animated dot-grid banner: an invisible cursor draws a long trail of squares whose tail
is eaten at a steady rate. One stroke writes the name, a later one takes it away.

GitHub serves README images without scripts or mouse events, so the cursor path is baked into CSS delays.

    python3 tools/banner.py assets/banner.svg
"""
import math
import sys

OUT = sys.argv[1]
SHIFT = float(sys.argv[2]) if len(sys.argv) > 2 else 0  # start time in seconds, for previewing frames
NAME = "luminarysrc"
BG, DOT, ON = "#212121", "#3a3a3a", "#fafafa"
CELL, COLS, ROWS = 16, 80, 20
SQ, R = 13.4, 2.4
T = 21                         # loop length, seconds
EAT = 36                       # squares removed from the tail per second, even while the cursor rests

# Cursor strokes: (start, end, points in cells). It rests between strokes while the tail catches up.
WRITE = (0, 3.0, [(4, 10), (13, 3), (28, 15), (44, 3), (59, 15), (73, 6), (76, 11), (70, 17)])
ERASE = (11.2, 14.0, [(75, 5), (73, 14), (60, 16), (45, 3), (29, 15), (14, 3), (5, 9), (6, 15)])
STROKES = [
    WRITE,
    (3.3, 4.9, [(70, 17), (50, 16), (30, 18), (12, 16), (4, 16)]),
    (9.2, 10.9, [(4, 16), (3, 8), (10, 3), (36, 1), (60, 3), (75, 5)]),
    ERASE,
    (15.2, 18.0, [(6, 15), (22, 17), (46, 15), (62, 8), (54, 3), (42, 7), (46, 14), (34, 16), (18, 9), (8, 5), (4, 10)]),
]

GLYPHS = {
    "l": ["110", "010", "010", "010", "010", "010", "111"],
    "u": ["00000", "00000", "10001", "10001", "10001", "10011", "01101"],
    "m": ["00000", "00000", "11010", "10101", "10101", "10101", "10101"],
    "i": ["010", "000", "110", "010", "010", "010", "111"],
    "n": ["00000", "00000", "10110", "11001", "10001", "10001", "10001"],
    "a": ["00000", "00000", "01110", "00001", "01111", "10001", "01111"],
    "r": ["00000", "00000", "10110", "11001", "10000", "10000", "10000"],
    "y": ["00000", "00000", "10001", "10001", "01111", "00001", "00001", "01110"],
    "s": ["00000", "00000", "01111", "10000", "01110", "00001", "11110"],
    "c": ["00000", "00000", "01110", "10001", "10000", "10001", "01110"],
}

width = sum(len(GLYPHS[c][0]) + 1 for c in NAME) - 1
col, top = (COLS - width) // 2, 6
letters = []
for ch in NAME:
    for y, row in enumerate(GLYPHS[ch]):
        letters += [(col + x, top + y) for x, b in enumerate(row) if b == "1"]
    col += len(GLYPHS[ch][0]) + 1



def spline(pts):
    """Catmull-Rom through pts, sampled densely, with cumulative length."""
    p = [pts[0], *pts, pts[-1]]
    out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        for i in range(200):
            u = i / 200
            out.append(tuple(.5 * (2 * b[k] + (c[k] - a[k]) * u + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * u ** 2
                                   + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * u ** 3) for k in (0, 1)))
    out.append(pts[-1])
    dist = [0]
    for q, r in zip(out, out[1:]):
        dist.append(dist[-1] + math.dist(q, r))
    return out, dist


# Walk the strokes cell by cell; corners get a filler square so the trail stays connected.
heads, last = [], None
for t0, t1, pts in STROKES:
    curve, dist = spline(pts)
    for (x, y), d in zip(curve, dist):
        p = d / dist[-1]
        ease = p + math.sin(2 * math.pi * p) / (2 * math.pi) * .6   # slow start and end, like a hand
        t = t0 + (t1 - t0) * ease
        c = (min(max(round(x), 1), COLS - 2), min(max(round(y), 1), ROWS - 2))
        if c == last:
            continue
        if last and c[0] != last[0] and c[1] != last[1]:
            heads.append((c[0], last[1], t))
        heads.append((*c, t))
        last = c

# The trail is a queue: the tail drops one square every 1/EAT seconds. Time out when each square goes.
trail, free = [], 0.0
for x, y, t in heads:
    free = max(free, t + .5) + 1 / EAT
    trail.append((x, y, t, free))
assert free < T, f"tail still visible at loop end: {free:.1f}s"


def near(stroke, x, i):
    """When the head (i=2) or tail (i=3) of a stroke passes column x."""
    cells = [c for c in trail if stroke[0] <= c[2] <= stroke[1]]
    return min(cells, key=lambda c: abs(c[0] - x))[i]


squares, durations = [], set()


def square(x, y, on, off, cls=""):
    o = (CELL - SQ) / 2
    ms = round((off - on) * 20) * 50     # share keyframes between squares with similar lifetimes
    durations.add(ms)
    delay = (on - SHIFT) % T - T         # negative, so every loop is already running on load
    squares.append(f'<use href="#s" class="k{ms}{cls}" x="{x * CELL + o:.1f}" y="{y * CELL + o:.1f}" '
                   f'style="animation-delay:{delay:.2f}s"/>')


for c in trail:
    square(*c)
for x, y in letters:
    square(x, y, near(WRITE, x, 2), near(ERASE, x, 3), " n")

frames = "\n".join(f".k{ms}{{animation-name:k{ms}}}@keyframes k{ms}{{0%{{opacity:1}}{ms / T / 10:.2f}%,100%{{opacity:0}}}}"
                   for ms in sorted(durations))

svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {COLS * CELL} {ROWS * CELL}" width="{COLS * CELL}" height="{ROWS * CELL}" role="img" aria-label="{NAME}">
<style>
use{{fill:{ON};opacity:0;animation:{T}s step-end infinite}}
{frames}
@media (prefers-reduced-motion:reduce){{use{{animation:none!important}}.n{{opacity:1}}}}
</style>
<defs>
<rect id="s" width="{SQ}" height="{SQ}" rx="{R}"/>
<pattern id="g" width="{CELL}" height="{CELL}" patternUnits="userSpaceOnUse"><path d="M8 6.5v3M6.5 8h3" stroke="{DOT}"/></pattern>
</defs>
<rect width="100%" height="100%" rx="12" fill="{BG}"/>
<rect x="{CELL}" y="{CELL}" width="{(COLS - 2) * CELL}" height="{(ROWS - 2) * CELL}" fill="url(#g)"/>
{chr(10).join(squares)}
</svg>
"""
with open(OUT, "w") as f:
    f.write(svg)
print(f"{OUT}: {len(svg) // 1024} KB, {len(trail)} trail + {len(letters)} name squares, ends {free:.1f}s of {T}s")
