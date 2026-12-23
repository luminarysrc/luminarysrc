"""Animated dot-grid banner: a trail of squares writes the name in cursive, holds it, then the tail eats it.

GitHub serves README images without scripts, so all timing is baked into CSS delays.

    python3 tools/banner.py assets/banner-handwriting.svg
"""
import math
import sys

OUT = sys.argv[1]
SHIFT = float(sys.argv[2]) if len(sys.argv) > 2 else 0  # start time in seconds, for previewing frames
NAME = "luminarysrc"
BG, DOT, ON = "#212121", "#3a3a3a", "#fafafa"
W, H, COLS, ROWS = 1280, 320, 100, 25
CELL = W / COLS
SQ, R = CELL * .84, CELL * .15
BASE = 17                                     # grid row of the baseline
WRITE, HOLD, EAT, REST = 6.5, 6.0, 2.6, .6    # seconds
T = WRITE + HOLD + EAT + REST

# Cursive letters: (advance, strokes). Points are in cells, y up from the baseline, x-height 8.
# Each stroke is a smooth curve; a new stroke starts where the pen makes a sharp turn.
GLYPHS = {
    "l": (6.5, [[(0, 1), (3, 6), (5, 12), (4.2, 15), (2.6, 13), (2.2, 6), (3, 1.2), (4.6, 0), (6.5, 1)]]),
    "u": (11, [[(0, 1), (2, 5), (2.8, 8)], [(2.8, 8), (2.8, 3), (4.2, .1), (6.2, .8), (8, 4), (8.6, 8)],
               [(8.6, 8), (8.5, 3), (9.4, .1), (11, 1)]]),
    "m": (12, [[(0, 1), (1.4, 5), (2, 8)], [(2, 8), (2, 0)], [(2, 0), (2.3, 5), (4, 8), (5.8, 6.5), (6, 0)],
               [(6, 0), (6.3, 5), (8, 8), (9.8, 6.5), (9.9, 2), (10.6, .1), (12, 1)]]),
    "i": (5.3, [[(0, 1), (2, 5), (2.8, 8)], [(2.8, 8), (2.7, 3), (3.6, .1), (5.3, 1)]]),
    "n": (8, [[(0, 1), (1.4, 5), (2, 8)], [(2, 8), (2, 0)],
              [(2, 0), (2.3, 5), (4, 8), (5.8, 6.5), (5.9, 2), (6.6, .1), (8, 1)]]),
    "a": (9.7, [[(0, 1), (2, 5), (4.5, 8), (7, 7)], [(7, 7), (4.5, 8), (2.2, 6), (1.7, 2.5), (3.8, 0), (6.2, 2), (7.2, 8)],
                [(7.2, 8), (7.1, 3), (8, .1), (9.7, 1)]]),
    "r": (7.6, [[(0, 1), (1.6, 5), (2, 9)], [(2, 9), (3, 7.6), (5.2, 7.6)], [(5.2, 7.6), (5, 3), (6, .1), (7.6, 1)]]),
    "y": (9.5, [[(0, 1), (2, 5), (2.5, 8)], [(2.5, 8), (2.4, 3), (3.8, .1), (6, 1.2), (7.3, 5), (7.8, 8)],
                [(7.8, 8), (7.6, 0), (6.8, -4.5), (4.8, -6), (3.6, -4.5), (6, -1.5), (9.5, 1)]]),
    "s": (7.5, [[(0, 1), (2.5, 5), (4, 9)], [(4, 9), (4.6, 5.5), (6, 3), (5, .3), (2.6, 0), (1.4, 1.4)],
                [(1.4, 1.4), (2.6, 0), (5, 0), (7.5, 1)]]),
    "c": (7.5, [[(0, 1), (2, 5.5), (4.3, 8), (6.4, 6.6)], [(6.4, 6.6), (4.3, 8), (2, 6), (1.6, 2.8), (3.8, 0), (6, .4), (7.5, 2)]]),
}


def spline(pts):
    """Catmull-Rom curve through pts."""
    p = [pts[0], *pts, pts[-1]]
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        for i in range(60):
            u = i / 60
            yield tuple(.5 * (2 * b[k] + (c[k] - a[k]) * u + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * u ** 2
                              + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * u ** 3) for k in (0, 1))
    yield pts[-1]


# Follow the pen cell by cell; corners get a filler square so the line stays connected.
x0 = (COLS - 1 - sum(GLYPHS[c][0] for c in NAME)) / 2
path, dots = [], []
for ch in NAME:
    adv, strokes = GLYPHS[ch]
    for stroke in strokes:
        for x, y in spline(stroke):
            c = (round(x0 + x), BASE - round(y))
            if path and c == path[-1]:
                continue
            if path and c[0] != path[-1][0] and c[1] != path[-1][1]:
                path.append((c[0], path[-1][1]))
            path.append(c)
    if ch == "i":
        dots.append((round(x0 + 2.8), BASE - 11))
    x0 += adv
path += dots                                  # dot the i last, as by hand

# A square lights on the pen's first visit and goes out when the tail makes its last one.
first, final = {}, {}
for i, c in enumerate(path):
    first.setdefault(c, i / len(path))
    final[c] = i / len(path)
for x, y in dots:                             # the dot leaves together with its i
    final[x, y] = final[x, y + 3]

squares, durations = [], set()
for (x, y), p in first.items():
    on, off = p * WRITE, WRITE + HOLD + final[x, y] * EAT
    ms = round((off - on) * 20) * 50          # share keyframes between squares with similar lifetimes
    durations.add(ms)
    delay = (on - SHIFT) % T - T              # negative, so the loop is already running on load
    o = (CELL - SQ) / 2
    squares.append(f'<use href="#s" class="k{ms}" x="{x * CELL + o:.1f}" y="{y * CELL + o:.1f}" style="animation-delay:{delay:.2f}s"/>')

frames = "\n".join(f".k{ms}{{animation-name:k{ms}}}@keyframes k{ms}{{0%{{opacity:1}}{ms / T / 10:.2f}%,100%{{opacity:0}}}}"
                   for ms in sorted(durations))
m = CELL / 2
svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{NAME}">
<style>
use{{fill:{ON};opacity:0;animation:{T:.2f}s step-end infinite}}
{frames}
@media (prefers-reduced-motion:reduce){{use{{animation:none!important;opacity:1}}}}
</style>
<defs>
<rect id="s" width="{SQ:.2f}" height="{SQ:.2f}" rx="{R:.2f}"/>
<pattern id="g" width="{CELL}" height="{CELL}" patternUnits="userSpaceOnUse"><path d="M{m} {m - 1.3:.1f}v2.6M{m - 1.3:.1f} {m}h2.6" stroke="{DOT}"/></pattern>
</defs>
<rect width="100%" height="100%" rx="12" fill="{BG}"/>
<rect x="{CELL}" y="{CELL}" width="{W - 2 * CELL}" height="{H - 2 * CELL}" fill="url(#g)"/>
{chr(10).join(squares)}
</svg>
"""
with open(OUT, "w") as f:
    f.write(svg)
print(f"{OUT}: {len(svg) // 1024} KB, {len(squares)} squares, {T:.1f}s loop")
