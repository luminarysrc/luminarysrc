"""Animated SVG banner for the profile README.

Crescent-lit planet with a glowing ring (matches the avatar), twinkling stars, shooting stars, a faint nebula,
and the name in a gradient with a glow and a passing shine. Text is converted to paths so it renders the same
everywhere.

    python -m venv venv && venv/bin/pip install fonttools
    venv/bin/python tools/banner.py /path/to/GoogleSansFlex.ttf assets/banner.svg

Colours come from the Caelestia scheme at the time of writing; change C to re-theme.
"""
import random
import sys

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

FONT, OUT = sys.argv[1], sys.argv[2]
W, H = 1280, 320
C = dict(primary="#b4c5ff", secondary="#c1c5dd", tertiary="#e2bbdb", surface="#121318",
         surfaceHi="#1c1f2a", onSurfaceVariant="#c5c6d0", cyan="#9fd8ff")
rnd = random.Random(7)

font = TTFont(FONT)
cmap = font.getBestCmap()
upm = font["head"].unitsPerEm


def text_path(s, x, baseline, size, wght, fill, extra=""):
    gs = font.getGlyphSet(location={"wght": wght})
    sc = size / upm
    d, pen_x = [], 0.0
    for ch in s:
        g = cmap.get(ord(ch))
        if g is None:
            continue
        pen = SVGPathPen(gs)
        gs[g].draw(TransformPen(pen, (sc, 0, 0, -sc, x + pen_x, baseline)))
        d.append(pen.getCommands())
        pen_x += gs[g].width * sc
    return f'<path d="{" ".join(d)}" fill="{fill}" {extra}/>', pen_x


def sparkle(cx, cy, r, fill, cls):
    k = r * 0.12
    return (f'<path class="{cls}" style="transform-origin:{cx}px {cy}px" fill="{fill}" '
            f'd="M{cx} {cy-r} Q{cx+k} {cy-k} {cx+r} {cy} Q{cx+k} {cy+k} {cx} {cy+r} '
            f'Q{cx-k} {cy+k} {cx-r} {cy} Q{cx-k} {cy-k} {cx} {cy-r}Z"/>')


# --- planet geometry
PX, PY, PR = 1015, 160, 80
RX, RY, ROT = 178, 34, -17
ORBIT = f"M{PX - RX} {PY} a{RX} {RY} 0 1 0 {2 * RX} 0 a{RX} {RY} 0 1 0 {-2 * RX} 0"

# --- stars (keep the planet and its ring clear)
stars = []
for i in range(120):
    x, y = rnd.uniform(12, W - 12), rnd.uniform(12, H - 12)
    if 815 < x < 1215 and 60 < y < 262:
        continue
    r = rnd.choice([0.7, 0.9, 1.1, 1.3, 1.7])
    col = rnd.choice([C["onSurfaceVariant"]] * 3 + [C["primary"], C["tertiary"]])
    stars.append(f'<circle class="tw{i % 6}" cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{col}"/>')
sparkles = [sparkle(860, 50, 11, C["secondary"], "sp0"), sparkle(1200, 262, 8, C["tertiary"], "sp1"),
            sparkle(1225, 52, 6, C["primary"], "sp2"), sparkle(612, 262, 7, C["primary"], "sp1")]

# --- name
NX, NB, NS, NW = 96, 190, 92, 600
name, name_w = text_path("luminarysrc", NX, NB, NS, NW, "url(#nm)")
shine = text_path("luminarysrc", NX, NB, NS, NW, "url(#shine)")[0]
nx1, nx2 = NX, NX + name_w

css = """
.tw0,.tw1,.tw2,.tw3,.tw4,.tw5{animation:tw 4s ease-in-out infinite}
.tw1{animation-duration:5.3s;animation-delay:-1.1s} .tw2{animation-duration:3.4s;animation-delay:-2.2s}
.tw3{animation-duration:6.1s;animation-delay:-.6s} .tw4{animation-duration:4.7s;animation-delay:-3.4s}
.tw5{animation-duration:3.9s;animation-delay:-1.7s}
@keyframes tw{0%,100%{opacity:.25}50%{opacity:1}}
.sp0,.sp1,.sp2{animation:sp 3.6s ease-in-out infinite} .sp1{animation-delay:-1.2s} .sp2{animation-delay:-2.4s}
@keyframes sp{0%,100%{transform:scale(.55);opacity:.5}50%{transform:scale(1);opacity:1}}
.halo{animation:halo 6s ease-in-out infinite}
@keyframes halo{0%,100%{opacity:.45}50%{opacity:.75}}
.neb{animation:neb 14s ease-in-out infinite}
@keyframes neb{0%,100%{transform:translateX(0)}50%{transform:translateX(40px)}}
.m1,.m2,.m3{opacity:0;animation:met 9s ease-out infinite} .m2{animation-duration:13s;animation-delay:4s}
.m3{animation-duration:17s;animation-delay:9s}
@keyframes met{0%{opacity:0;transform:translate(0,0)}1%{opacity:1}7%{opacity:0;transform:translate(-260px,140px)}
100%{opacity:0;transform:translate(-260px,140px)}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
"""


def ring(width, opacity, extra=""):
    return (f'<ellipse cx="{PX}" cy="{PY}" rx="{RX}" ry="{RY}" fill="none" stroke="url(#rg)" '
            f'stroke-width="{width}" opacity="{opacity}" {extra}/>')


def spark():
    return (f'<g><circle r="7" fill="#fff" opacity=".35" filter="url(#b3)"/><circle r="2.4" fill="#fff"/>'
            f'<animateMotion dur="8s" repeatCount="indefinite" path="{ORBIT}"/></g>')


ring_layer = f"""{ring(7, .55, 'filter="url(#b3)"')}
{ring(2, .95)}
{spark()}"""

svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{C['surfaceHi']}"/><stop offset="1" stop-color="{C['surface']}"/></linearGradient>
<linearGradient id="lit" x1="0.1" y1="0.05" x2="0.45" y2="0.95"><stop offset="0" stop-color="{C['cyan']}"/><stop offset=".5" stop-color="{C['primary']}"/><stop offset="1" stop-color="{C['tertiary']}"/></linearGradient>
<radialGradient id="dark" cx="0.62" cy="0.4" r="0.75"><stop offset="0" stop-color="#262a3d"/><stop offset="1" stop-color="#14151f"/></radialGradient>
<linearGradient id="rg" gradientUnits="userSpaceOnUse" x1="{PX - RX}" y1="0" x2="{PX + RX}" y2="0"><stop offset="0" stop-color="{C['cyan']}"/><stop offset=".5" stop-color="{C['primary']}"/><stop offset="1" stop-color="{C['tertiary']}"/></linearGradient>
<linearGradient id="nm" gradientUnits="userSpaceOnUse" x1="{nx1}" y1="0" x2="{nx2}" y2="0"><stop offset="0" stop-color="{C['primary']}"/><stop offset="0.5" stop-color="{C['tertiary']}"/><stop offset="1" stop-color="{C['primary']}"/></linearGradient>
<linearGradient id="shine" gradientUnits="userSpaceOnUse" x1="{nx1 - 140}" y1="0" x2="{nx1}" y2="-40">
<stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".85"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>
<animateTransform attributeName="gradientTransform" type="translate" values="0 0;{nx2 - nx1 + 180} 0;{nx2 - nx1 + 180} 0" keyTimes="0;.3;1" dur="7s" calcMode="spline" keySplines=".45 0 .55 1;0 0 1 1" repeatCount="indefinite"/>
</linearGradient>
<linearGradient id="met" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff" stop-opacity=".9"/></linearGradient>
<filter id="b3" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3"/></filter>
<filter id="b6" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="6"/></filter>
<filter id="b28" x="-80%" y="-80%" width="260%" height="260%"><feGaussianBlur stdDeviation="28"/></filter>
<filter id="b40" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="40"/></filter>
<filter id="gw" x="-10%" y="-40%" width="120%" height="180%"><feGaussianBlur stdDeviation="7"/></filter>
<mask id="crescent" maskUnits="userSpaceOnUse" x="{PX - PR - 20}" y="{PY - PR - 20}" width="{2 * PR + 40}" height="{2 * PR + 40}">
<circle cx="{PX}" cy="{PY}" r="{PR}" fill="#fff"/>
<circle cx="{PX + PR * 0.36}" cy="{PY - PR * 0.1}" r="{PR * 0.97}" fill="#000" filter="url(#b6)"/>
</mask>
<clipPath id="front"><rect x="{PX - RX - 20}" y="{PY}" width="{2 * RX + 40}" height="{RY + 20}"/></clipPath>
<clipPath id="card"><rect width="{W}" height="{H}" rx="24"/></clipPath>
</defs>
<style>{css}</style>
<g clip-path="url(#card)">
<rect width="{W}" height="{H}" fill="url(#bg)"/>
<g filter="url(#b40)" class="neb">
<ellipse cx="640" cy="250" rx="260" ry="55" fill="{C['primary']}" opacity=".07"/>
<ellipse cx="820" cy="215" rx="200" ry="45" fill="{C['tertiary']}" opacity=".07"/>
<ellipse cx="300" cy="60" rx="220" ry="40" fill="{C['tertiary']}" opacity=".04"/>
</g>
{chr(10).join(stars)}
<g class="m1"><rect x="0" y="-1" width="110" height="2" rx="1" fill="url(#met)" transform="translate(1180 30) rotate(152)"/></g>
<g class="m2"><rect x="0" y="-1" width="80" height="1.6" rx="1" fill="url(#met)" transform="translate(560 20) rotate(150)"/></g>
<g class="m3"><rect x="0" y="-1" width="95" height="1.8" rx="1" fill="url(#met)" transform="translate(820 10) rotate(155)"/></g>
{chr(10).join(sparkles)}
<circle class="halo" cx="{PX - 22}" cy="{PY + 4}" r="{PR + 6}" fill="url(#lit)" filter="url(#b28)"/>
<g transform="rotate({ROT} {PX} {PY})">
{ring_layer}
</g>
<circle cx="{PX}" cy="{PY}" r="{PR}" fill="url(#dark)"/>
<circle cx="{PX}" cy="{PY}" r="{PR}" fill="url(#lit)" mask="url(#crescent)"/>
<circle cx="{PX}" cy="{PY}" r="{PR - 0.8}" fill="none" stroke="url(#lit)" stroke-width="1.6" opacity=".9" mask="url(#crescent)"/>
<g transform="rotate({ROT} {PX} {PY})"><g clip-path="url(#front)">
{ring_layer}
</g></g>
<g filter="url(#gw)" opacity=".55">{name}</g>
{name}
{shine}
</g>
</svg>
"""
open(OUT, "w").write(svg)
print(OUT, len(svg), "bytes")
