#!/usr/bin/env python3
"""Regenerate the animated SVGs in assets/ and README.md from progress.json.

Run from anywhere:   python3 scripts/generate.py

Edit progress.json after each puzzle (stars 0-2 per day, languages used),
run this script, commit. Standard library only.
"""
import json
import math
import os
import random
from urllib.parse import quote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")
os.makedirs(ASSETS, exist_ok=True)

with open(os.path.join(ROOT, "progress.json")) as f:
    P = json.load(f)

YEAR = P["year"]
NDAYS = P.get("days_total", 12)
MAXSTARS = NDAYS * 2
DAYS = {int(k): v for k, v in P["days"].items()}
REPO = "TheJaiv/advent-of-code-2026"


def stars(d):
    return min(2, max(0, DAYS.get(d, {}).get("stars", 0)))


TOTAL = sum(stars(d) for d in range(1, NDAYS + 1))
CLEARED = sum(1 for d in range(1, NDAYS + 1) if stars(d) == 2)
STREAK = 0
for _d in range(1, NDAYS + 1):
    if stars(_d) == 2:
        STREAK += 1
    else:
        break
NEXT = next((d for d in range(1, NDAYS + 1) if stars(d) < 2), None)
PCT = TOTAL / MAXSTARS if MAXSTARS else 0
LANGS = []
for _d in sorted(DAYS):
    for _l in DAYS[_d].get("langs", []):
        if _l not in LANGS:
            LANGS.append(_l)

# ---------------------------------------------------------------- palette
GOLD = "#ffd84d"
CYAN = "#5ad7ff"
PINK = "#ff6ec7"
GREEN = "#7cf5a0"
RED = "#ff5d73"
MUTED = "#8892c7"
ORN = [RED, GOLD, CYAN, GREEN, PINK]

FONT = ("font-family:'Segoe UI',system-ui,-apple-system,Helvetica,Arial,sans-serif;")
MONO = ("font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;")


def star_points(cx, cy, R, r=None):
    r = r or R * 0.42
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rad = R if i % 2 == 0 else r
        pts.append(f"{cx + rad * math.cos(ang):.1f},{cy + rad * math.sin(ang):.1f}")
    return " ".join(pts)


def wave(base, amp, period, phase, width=1600, h=400):
    pts = []
    x = 0
    while x <= width:
        y = base + amp * math.sin(2 * math.pi * x / period + phase)
        pts.append(f"{x},{y:.1f}")
        x += 10
    return "M" + " L".join(pts) + f" L{width},{h} L0,{h} Z"


def svg_wrap(w, h, title, body, defs="", css=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
        f'width="{w}" height="{h}" role="img" aria-label="{title}">\n'
        f"<title>{title}</title>\n"
        f"<defs>{defs}</defs>\n<style>{css}</style>\n{body}\n</svg>\n"
    )


COMMON_CSS = (
    "text{" + FONT + "}"
    ".tw{animation:tw 3s ease-in-out infinite}"
    "@keyframes tw{0%,100%{opacity:.12}50%{opacity:1}}"
    ".fall{animation:fall linear infinite}"
    "@keyframes fall{from{transform:translateY(-30px)}to{transform:translateY(var(--h,340px))}}"
    ".sway{animation:sway ease-in-out infinite alternate}"
    "@keyframes sway{from{transform:translateX(-12px)}to{transform:translateX(12px)}}"
    ".twk{transform-box:fill-box;transform-origin:center;animation:twk 2.4s ease-in-out infinite}"
    "@keyframes twk{0%,100%{transform:scale(1);opacity:1}50%{transform:scale(1.18);opacity:.82}}"
    ".blink{animation:blink 2s ease-in-out infinite}"
    "@keyframes blink{0%,100%{opacity:1}50%{opacity:.6}}"
    ".in{animation:in 1.2s ease both}"
    "@keyframes in{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}"
    ".w1{animation:wv 9s linear infinite}.w2{animation:wv 14s linear infinite}"
    "@keyframes wv{from{transform:translateX(0)}to{transform:translateX(-500px)}}"
)

GLOW = (
    '<filter id="glow" x="-60%" y="-60%" width="220%" height="220%">'
    '<feGaussianBlur stdDeviation="3.5" result="b"/>'
    '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
    '<filter id="glowbig" x="-80%" y="-80%" width="260%" height="260%">'
    '<feGaussianBlur stdDeviation="9" result="b"/>'
    '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
)
GOLD_GRAD = (
    '<linearGradient id="gold" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0" stop-color="#fff6b0"/><stop offset=".55" stop-color="#ffd84d"/>'
    '<stop offset="1" stop-color="#ff9f1c"/></linearGradient>'
)


def snow(rnd, n, w, h, rmin=1.2, rmax=3.4):
    out = []
    for _ in range(n):
        x = rnd.uniform(0, w)
        r = rnd.uniform(rmin, rmax)
        dur = rnd.uniform(7, 15)
        delay = -rnd.uniform(0, dur)
        sw = rnd.uniform(3, 6)
        sdelay = -rnd.uniform(0, sw)
        op = rnd.uniform(0.5, 0.95)
        out.append(
            f'<g class="sway" style="animation-duration:{sw:.1f}s;animation-delay:{sdelay:.1f}s">'
            f'<circle class="fall" cx="{x:.0f}" cy="0" r="{r:.1f}" fill="#fff" opacity="{op:.2f}" '
            f'style="--h:{h + 40}px;animation-duration:{dur:.1f}s;animation-delay:{delay:.1f}s"/></g>'
        )
    return "\n".join(out)


def twinkles(rnd, n, w, h):
    out = []
    for _ in range(n):
        out.append(
            f'<circle class="tw" cx="{rnd.uniform(0, w):.0f}" cy="{rnd.uniform(0, h):.0f}" '
            f'r="{rnd.uniform(0.6, 1.6):.1f}" fill="#cdd6ff" '
            f'style="animation-duration:{rnd.uniform(2, 5):.1f}s;animation-delay:-{rnd.uniform(0, 5):.1f}s"/>'
        )
    return "\n".join(out)


# ================================================================== banner
def make_banner():
    W, H = 1000, 300
    rnd = random.Random(7)
    defs = (
        GLOW + GOLD_GRAD
        + '<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0" stop-color="#070b1a"/><stop offset=".6" stop-color="#1a1145"/>'
        '<stop offset="1" stop-color="#2a1457"/></linearGradient>'
        '<radialGradient id="aur" cx=".85" cy=".2" r=".6">'
        '<stop offset="0" stop-color="#5ad7ff" stop-opacity=".30"/>'
        '<stop offset="1" stop-color="#5ad7ff" stop-opacity="0"/></radialGradient>'
        '<linearGradient id="shimmer" x1="0" y1="0" x2="1" y2="0" spreadMethod="reflect">'
        '<stop offset="0" stop-color="#ffffff"/><stop offset=".5" stop-color="#8fd3ff"/>'
        '<stop offset="1" stop-color="#ffffff"/>'
        '<animate attributeName="x1" values="0;1" dur="4s" repeatCount="indefinite"/>'
        '<animate attributeName="x2" values="1;2" dur="4s" repeatCount="indefinite"/>'
        "</linearGradient>"
        '<linearGradient id="w1" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0" stop-color="#2dd4bf" stop-opacity=".38"/>'
        '<stop offset=".25" stop-color="#2dd4bf" stop-opacity=".04"/>'
        '<stop offset="1" stop-color="#2dd4bf" stop-opacity="0"/></linearGradient>'
        '<linearGradient id="w2" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0" stop-color="#8b5cf6" stop-opacity=".4"/>'
        '<stop offset=".25" stop-color="#8b5cf6" stop-opacity=".04"/>'
        '<stop offset="1" stop-color="#8b5cf6" stop-opacity="0"/></linearGradient>'
    )
    css = COMMON_CSS + (
        ".t1{" + FONT + "font-weight:800;letter-spacing:7px}"
        ".t2{" + FONT + "font-weight:900;letter-spacing:6px}"
        ".sub{" + FONT + "font-weight:500;letter-spacing:2px}"
        ".bigstar{transform-box:fill-box;transform-origin:center;animation:bs 3.2s ease-in-out infinite}"
        "@keyframes bs{0%,100%{transform:scale(1) rotate(0)}50%{transform:scale(1.08) rotate(4deg)}}"
    )
    cx, cy = 850, 125
    body = f"""
<rect width="{W}" height="{H}" rx="18" fill="url(#bg)"/>
<rect width="{W}" height="{H}" rx="18" fill="url(#aur)"/>
{twinkles(rnd, 70, W, 250)}
<g class="in" style="animation-delay:.1s">
  <text class="t1" x="56" y="112" font-size="56" fill="url(#shimmer)">ADVENT OF CODE</text>
</g>
<g class="in" style="animation-delay:.4s">
  <text class="t2" x="54" y="196" font-size="92" fill="url(#gold)" filter="url(#glow)">{YEAR}</text>
</g>
<g class="in" style="animation-delay:.8s">
  <text class="sub" x="58" y="236" font-size="18" fill="#9fb0ff">{NDAYS} DAYS  &#183;  {" &amp; ".join(LANGS) if LANGS else "CODE"}  &#183;  ONE STAR AT A TIME</text>
</g>
<g filter="url(#glowbig)"><polygon class="bigstar" points="{star_points(cx, cy, 78)}" fill="url(#gold)"/></g>
<text x="{cx}" y="{cy + 122}" text-anchor="middle" font-size="34" font-weight="800" fill="{GOLD}">{TOTAL}<tspan fill="{MUTED}" font-size="22"> / {MAXSTARS}</tspan></text>
<g class="w1"><path d="{wave(268, 9, 500, 0)}" fill="url(#w1)"/></g>
<g class="w2"><path d="{wave(280, 7, 250, 1.6)}" fill="url(#w2)"/></g>
{snow(rnd, 46, W, H)}
"""
    return svg_wrap(W, H, f"Advent of Code {YEAR}: {TOTAL} of {MAXSTARS} stars", body, defs, css)


# ================================================================ calendar
def make_calendar():
    W = 1000
    cw, ch, gap = 140, 150, 16
    x0, y0 = 40, 84
    rows = math.ceil(NDAYS / 6)
    H = y0 + rows * ch + (rows - 1) * gap + 34
    defs = (
        GLOW + GOLD_GRAD
        + '<linearGradient id="done" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0" stop-color="#1d2c5e"/><stop offset="1" stop-color="#10404a"/></linearGradient>'
        '<linearGradient id="part" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0" stop-color="#1c2252"/><stop offset="1" stop-color="#2b2350"/></linearGradient>'
        '<linearGradient id="bgc" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0" stop-color="#0a0e1f"/><stop offset="1" stop-color="#150f38"/></linearGradient>'
    )
    css = COMMON_CSS + (
        ".bp{animation:bp 3s ease-in-out infinite}"
        "@keyframes bp{0%,100%{stroke-opacity:.5}50%{stroke-opacity:1}}"
        ".march{stroke-dasharray:6 6;animation:march 1s linear infinite}"
        "@keyframes march{to{stroke-dashoffset:-12}}"
        ".num{" + FONT + "font-weight:800}"
        ".cap{" + FONT + "font-weight:700;letter-spacing:3px}"
    )
    parts = [f'<rect width="{W}" height="{H}" rx="18" fill="url(#bgc)"/>']
    parts.append(
        f'<text class="cap" x="40" y="50" font-size="20" fill="#cdd6ff">ADVENT CALENDAR</text>'
        f'<text x="960" y="50" text-anchor="end" font-size="16" font-weight="700" fill="{GOLD}">'
        f'{TOTAL} of {MAXSTARS} stars collected</text>'
    )
    for d in range(1, NDAYS + 1):
        i = d - 1
        col, row = i % 6, i // 6
        x = x0 + col * (cw + gap)
        y = y0 + row * (ch + gap)
        s = stars(d)
        nxt = d == NEXT
        if s == 2:
            fill, stroke, sw, extra = "url(#done)", GOLD, 1.6, ' class="bp"'
        elif s == 1:
            fill, stroke, sw, extra = "url(#part)", "#b8923a", 1.4, ""
        elif nxt:
            fill, stroke, sw, extra = "#0f1430", CYAN, 1.6, ' class="march"'
        else:
            fill, stroke, sw, extra = "#0f1430", "#2b3157", 1.2, ""
        langs = " ".join(DAYS.get(d, {}).get("langs", []))
        orn = ORN[i % len(ORN)]
        lit = s > 0
        g = [f'<g transform="translate({x},{y})"><g class="in" style="animation-delay:{0.05 * d:.2f}s">']
        g.append(f'<rect width="{cw}" height="{ch}" rx="16" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{extra}/>')
        # hanging ornament
        g.append(f'<line x1="{cw - 22}" y1="0" x2="{cw - 22}" y2="16" stroke="#59608f" stroke-width="1"/>')
        if lit:
            g.append(
                f'<circle class="blink" cx="{cw - 22}" cy="24" r="7" fill="{orn}" filter="url(#glow)" '
                f'style="animation-duration:{1.6 + (i % 4) * 0.4:.1f}s"/>'
            )
        else:
            g.append(f'<circle cx="{cw - 22}" cy="24" r="6" fill="#1a2040" stroke="#2e365f"/>')
        g.append(f'<text class="cap" x="16" y="30" font-size="11" fill="{MUTED}">DAY</text>')
        g.append(
            f'<text class="num" x="14" y="80" font-size="46" fill="{GOLD if s == 2 else "#e8ecff"}">{d:02d}</text>'
        )
        for k, sx in enumerate((cw / 2 - 26, cw / 2 + 26)):
            pts = star_points(sx, 114, 17)
            if k < s:
                g.append(
                    f'<polygon class="twk" points="{pts}" fill="url(#gold)" filter="url(#glow)" '
                    f'style="animation-delay:{(i * 0.37 + k * 0.5) % 2.4:.2f}s"/>'
                )
            else:
                g.append(
                    f'<polygon points="{pts}" fill="none" stroke="#3a4170" stroke-width="1.5" '
                    f'stroke-dasharray="3 3"/>'
                )
        label = langs if s > 0 else ("NEXT UP" if nxt else "")
        lcol = "#9fb0ff" if s > 0 else CYAN
        if label:
            g.append(
                f'<text x="{cw / 2}" y="{ch - 8}" text-anchor="middle" font-size="11" '
                f'font-weight="700" letter-spacing="2" fill="{lcol}">{label.replace("&", "&amp;")}</text>'
            )
        g.append("</g></g>")
        parts.append("".join(g))
    return svg_wrap(W, H, f"Advent calendar: {TOTAL} of {MAXSTARS} stars", "\n".join(parts), defs, css)


# =================================================================== stats
def make_stats():
    W, H = 1000, 214
    defs = (
        GLOW
        + '<linearGradient id="bar" x1="0" y1="0" x2="1" y2="0">'
        '<stop offset="0" stop-color="#ffd84d"/><stop offset=".6" stop-color="#ff9f1c"/>'
        '<stop offset="1" stop-color="#ff6ec7"/></linearGradient>'
        '<linearGradient id="shine" x1="0" y1="0" x2="1" y2="0">'
        '<stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".55"/>'
        '<stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
        '<linearGradient id="bgs" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0" stop-color="#0a0e1f"/><stop offset="1" stop-color="#150f38"/></linearGradient>'
    )
    bw = 920
    fw = bw * PCT
    css = COMMON_CSS + (".val{" + FONT + "font-weight:800}" ".lab{" + FONT + "font-weight:700;letter-spacing:3px}")
    tiles = [
        ("STARS", f"{TOTAL}", f" / {MAXSTARS}", GOLD),
        ("DAYS CLEARED", f"{CLEARED}", f" / {NDAYS}", CYAN),
        ("STREAK", f"{STREAK}", " day" + ("" if STREAK == 1 else "s"), PINK),
        ("NEXT UP", (f"Day {NEXT:02d}" if NEXT else "Done!"), "", GREEN),
    ]
    tw_, tg = 215, 20
    body = [f'<rect width="{W}" height="{H}" rx="18" fill="url(#bgs)"/>']
    for i, (lab, val, suf, col) in enumerate(tiles):
        x = 40 + i * (tw_ + tg)
        body.append(
            f'<g class="in" style="animation-delay:{0.1 * i:.1f}s">'
            f'<rect x="{x}" y="20" width="{tw_}" height="100" rx="14" fill="#11162e" stroke="#262d57"/>'
            f'<rect x="{x}" y="20" width="4" height="100" rx="2" fill="{col}"/>'
            f'<text class="lab" x="{x + 22}" y="48" font-size="11" fill="{MUTED}">{lab}</text>'
            f'<text class="val" x="{x + 22}" y="96" font-size="44" fill="{col}">{val}'
            f'<tspan font-size="20" fill="{MUTED}">{suf}</tspan></text></g>'
        )
    body.append(f'<text class="lab" x="40" y="148" font-size="11" fill="{MUTED}">PROGRESS</text>')
    body.append(
        f'<text x="960" y="148" text-anchor="end" font-size="13" font-weight="700" fill="{GOLD}">{PCT * 100:.1f}%</text>'
    )
    body.append(f'<rect x="40" y="156" width="{bw}" height="22" rx="11" fill="#11162e" stroke="#262d57"/>')
    if fw > 0:
        body.append(f'<clipPath id="clipbar"><rect x="40" y="156" width="{fw:.1f}" height="22" rx="11"/></clipPath>')
        body.append(
            f'<rect x="40" y="156" width="0" height="22" rx="11" fill="url(#bar)">'
            f'<animate attributeName="width" from="0" to="{fw:.1f}" dur="1.6s" fill="freeze" '
            f'calcMode="spline" keyTimes="0;1" keySplines=".2 .8 .2 1"/></rect>'
        )
        body.append(
            f'<g clip-path="url(#clipbar)"><rect x="-140" y="156" width="140" height="22" fill="url(#shine)">'
            f'<animate attributeName="x" from="{40 - 140}" to="{40 + fw:.1f}" dur="2.6s" begin="1.6s" repeatCount="indefinite"/>'
            f"</rect></g>"
        )
    for i in range(1, MAXSTARS):
        xx = 40 + bw * i / MAXSTARS
        body.append(
            f'<line x1="{xx:.1f}" y1="157" x2="{xx:.1f}" y2="177" stroke="#0b1020" '
            f'stroke-width="{2 if i % 2 == 0 else 1}" opacity=".7"/>'
        )
    for d in range(1, NDAYS + 1):
        xx = 40 + bw * (d - 0.5) / NDAYS
        body.append(
            f'<text x="{xx:.1f}" y="198" text-anchor="middle" font-size="10" fill="#5f6aa0" '
            f'style="{MONO}">{d:02d}</text>'
        )
    return svg_wrap(W, H, f"Stats: {TOTAL} stars, {CLEARED} days cleared, streak {STREAK}", "\n".join(body), defs, css)


# ===================================================================== tree
def make_tree():
    W, H = 400, 470
    rnd = random.Random(11)
    defs = (
        GLOW + GOLD_GRAD
        + '<linearGradient id="pine" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0" stop-color="#2bb26a"/><stop offset="1" stop-color="#0c5a34"/></linearGradient>'
        '<linearGradient id="bgt" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0" stop-color="#070b1a"/><stop offset="1" stop-color="#1a1145"/></linearGradient>'
    )
    css = COMMON_CSS + (
        ".cap{" + FONT + "font-weight:700;letter-spacing:2px}"
        ".topper{transform-box:fill-box;transform-origin:center;animation:tp 2.6s ease-in-out infinite}"
        "@keyframes tp{0%,100%{transform:scale(1)}50%{transform:scale(1.12)}}"
    )
    tiers = [  # apex_y, base_y, half_width, [(fraction, count), ...]
        (70, 165, 75, [(0.45, 1), (0.85, 3)]),
        (135, 255, 105, [(0.35, 2), (0.65, 3), (0.9, 4)]),
        (225, 360, 138, [(0.3, 3), (0.6, 4), (0.9, 4)]),
    ]
    slots = []
    for apex, base, hw, rows_ in tiers:
        for f, n in rows_:
            y = apex + f * (base - apex)
            half = hw * f * 0.78
            for k in range(n):
                x = 200 if n == 1 else 200 - half + 2 * half * k / (n - 1)
                slots.append((x, y))
    body = [f'<rect width="{W}" height="{H}" rx="20" fill="url(#bgt)"/>', twinkles(rnd, 40, W, 300)]
    body.append('<ellipse cx="200" cy="404" rx="160" ry="15" fill="#dfe8ff" opacity=".9"/>')
    body.append('<rect x="182" y="358" width="36" height="46" rx="3" fill="#6b4226"/>')
    for apex, base, hw, _ in reversed(tiers):
        body.append(
            f'<polygon points="200,{apex} {200 - hw},{base} {200 + hw},{base}" fill="url(#pine)" '
            f'stroke="#0a3f25" stroke-width="2" stroke-linejoin="round"/>'
        )
    full = TOTAL >= MAXSTARS
    if full:
        body.append(
            f'<g filter="url(#glowbig)"><polygon class="topper" points="{star_points(200, 54, 26)}" fill="url(#gold)"/></g>'
        )
    else:
        body.append(
            f'<polygon points="{star_points(200, 54, 24)}" fill="none" stroke="{GOLD}" '
            f'stroke-width="2" stroke-dasharray="4 4" opacity=".75"/>'
        )
    for i, (x, y) in enumerate(slots[:MAXSTARS]):
        if i < TOTAL:
            c = ORN[i % len(ORN)]
            body.append(
                f'<circle class="blink" cx="{x:.1f}" cy="{y:.1f}" r="7.5" fill="{c}" filter="url(#glow)" '
                f'style="animation-duration:{1.4 + (i % 5) * 0.45:.2f}s;animation-delay:-{(i * 0.43) % 2:.2f}s"/>'
                f'<circle cx="{x - 2:.1f}" cy="{y - 2.5:.1f}" r="1.8" fill="#fff" opacity=".85"/>'
            )
        else:
            body.append(
                f'<circle cx="{x:.1f}" cy="{y:.1f}" r="6.5" fill="#1a5a37" stroke="#49a874" '
                f'stroke-width="1.2" stroke-dasharray="2 2"/>'
            )
    body.append(snow(rnd, 22, W, H, 1.2, 3))
    body.append(
        f'<text x="200" y="444" text-anchor="middle" font-size="17" font-weight="800" fill="{GOLD}">'
        f'{TOTAL} / {MAXSTARS} lights on</text>'
    )
    body.append(
        f'<text class="cap" x="200" y="462" text-anchor="middle" font-size="9" fill="{MUTED}">'
        f'EVERY STAR LIGHTS A BULB</text>'
    )
    return svg_wrap(W, H, f"Star tree: {TOTAL} of {MAXSTARS} lights on", "\n".join(body), defs, css)


# =================================================================== footer
def make_footer():
    W, H = 1000, 120
    rnd = random.Random(5)
    defs = (
        GOLD_GRAD
        + '<linearGradient id="bgf" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0" stop-color="#070b1a"/><stop offset="1" stop-color="#2a1457"/></linearGradient>'
        '<linearGradient id="w1" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0" stop-color="#2dd4bf" stop-opacity=".38"/>'
        '<stop offset=".5" stop-color="#2dd4bf" stop-opacity=".05"/>'
        '<stop offset="1" stop-color="#2dd4bf" stop-opacity="0"/></linearGradient>'
        '<linearGradient id="w2" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0" stop-color="#8b5cf6" stop-opacity=".4"/>'
        '<stop offset=".5" stop-color="#8b5cf6" stop-opacity=".05"/>'
        '<stop offset="1" stop-color="#8b5cf6" stop-opacity="0"/></linearGradient>'
    )
    css = COMMON_CSS
    body = f"""
<rect width="{W}" height="{H}" rx="18" fill="url(#bgf)"/>
{twinkles(rnd, 30, W, 90)}
<g class="w1"><path d="{wave(78, 8, 500, 0, h=H)}" fill="url(#w1)"/></g>
<g class="w2"><path d="{wave(90, 6, 250, 1.6, h=H)}" fill="url(#w2)"/></g>
<polygon class="twk" points="{star_points(300, 52, 11)}" fill="url(#gold)"/>
<polygon class="twk" points="{star_points(700, 52, 11)}" fill="url(#gold)" style="animation-delay:-1s"/>
<text x="500" y="48" text-anchor="middle" font-size="20" font-weight="800" letter-spacing="3" fill="#e8ecff">KEEP THE STREAK ALIVE</text>
<text x="500" y="72" text-anchor="middle" font-size="12" letter-spacing="2" fill="{MUTED}">NEW PUZZLE EVERY DAY AT MIDNIGHT EST</text>
{snow(rnd, 18, W, H, 1.1, 2.6)}
"""
    return svg_wrap(W, H, "Footer", body, defs, css)


# ================================================================== README
def solution_links(d):
    folder = f"{YEAR}/day{d:02d}"
    path = os.path.join(ROOT, folder)
    if not os.path.isdir(path):
        return "—", "—"
    exts = (".cpp", ".py", ".c", ".rs", ".go", ".java", ".js", ".ts", ".kt", ".hs")
    sols = [fn for fn in sorted(os.listdir(path)) if fn.lower().endswith(exts)]
    links = " · ".join(f"[{fn}]({folder}/{fn})" for fn in sols) or "—"
    notes = f"[📝 notes]({folder}/NOTES.md)" if os.path.exists(os.path.join(path, "NOTES.md")) else "—"
    return links, notes


def make_readme():
    def badge(label, msg, color):
        return (
            f"https://img.shields.io/badge/{quote(label, safe='')}-{quote(msg, safe='')}-{color}"
            f"?style=for-the-badge&labelColor=0b1020"
        )

    badges = [
        f"[![Stars]({badge('stars', f'{TOTAL}/{MAXSTARS}', 'ffd84d')})](https://adventofcode.com/{YEAR})",
        f"[![Days]({badge('days cleared', f'{CLEARED}/{NDAYS}', '5ad7ff')})](#-the-calendar)",
        f"![Language]({badge('language', ' & '.join(LANGS) or 'tbd', 'ff6ec7')})",
        f"[![Last commit](https://img.shields.io/github/last-commit/{REPO}?style=for-the-badge&labelColor=0b1020&color=7cf5a0)](https://github.com/{REPO}/commits/main)",
    ]
    rows = []
    for d in range(1, NDAYS + 1):
        s = stars(d)
        p1 = "⭐" if s >= 1 else "☆"
        p2 = "⭐" if s >= 2 else "☆"
        langs = ", ".join(DAYS.get(d, {}).get("langs", [])) or "—"
        sol, notes = solution_links(d)
        rows.append(f"| {d:02d} | {p1} | {p2} | {langs} | {sol} | {notes} |")
    log = "\n".join(rows)
    past = P.get("past", {})
    past_rows = "\n".join(
        f"| {y} | {past[y]} / 50 |" for y in sorted(past, reverse=True)
    ) or f"| 2025 | — |"
    nxt_line = (
        f"**Next up:** [Day {NEXT:02d}](https://adventofcode.com/{YEAR}/day/{NEXT})" if NEXT else "**All stars collected.**"
    )
    return f"""<div align="center">

<img src="assets/banner.svg" alt="Advent of Code {YEAR}: {TOTAL} of {MAXSTARS} stars" width="100%">

<br>

{chr(10).join(badges)}

<br><br>

**{NDAYS} puzzles. {MAXSTARS} stars. One winter break.**
My solutions for [Advent of Code {YEAR}](https://adventofcode.com/{YEAR}), written in {" and ".join(LANGS) or "whatever fits"}.

{nxt_line}

</div>

---

## 🗓️ The Calendar

<div align="center">
<img src="assets/calendar.svg" alt="Advent calendar with {TOTAL} of {MAXSTARS} stars collected" width="100%">
</div>

## 📊 Dashboard

<div align="center">
<img src="assets/stats.svg" alt="Stats: {TOTAL} stars, {CLEARED} days cleared, streak {STREAK}" width="100%">
</div>

## 🎄 Star Tree and Daily Log

Every star collected switches on one bulb. Light all {MAXSTARS} and the topper star comes on.

<table>
<tr>
<td width="38%" valign="top" align="center">

<img src="assets/tree.svg" alt="Star tree: {TOTAL} of {MAXSTARS} lights on" width="100%">

</td>
<td valign="top">

| Day | P1 | P2 | Lang | Solutions | Notes |
|:---:|:--:|:--:|:----:|:----------|:-----:|
{log}

</td>
</tr>
</table>

## 🧰 Toolkit

```bash
./new_day.sh 3                      # create {YEAR}/day03 from the templates
g++ -O2 -std=c++17 part1.cpp -o a   # build a C++ solution
./a < input.txt                     # run it on the real input
python3 scripts/generate.py         # refresh this README and the animations
```

<details>
<summary><b>How the animations work</b></summary>

<br>

Everything above is plain SVG (CSS keyframes and SMIL), generated by
[`scripts/generate.py`](scripts/generate.py) from [`progress.json`](progress.json). No JavaScript,
no external services, so it renders anywhere GitHub renders images.

After solving a day:

1. Add it to `progress.json` (`"3": {{ "stars": 2, "langs": ["C++"] }}`).
2. Run `python3 scripts/generate.py`.
3. Commit and push. The calendar, stats, tree and table all update.

</details>

<details>
<summary><b>Repo layout</b></summary>

<br>

```
{YEAR}/dayNN/          solutions (part1/part2) and NOTES.md for each day
templates/             starting files copied by new_day.sh
assets/                generated animated SVGs
scripts/generate.py    regenerates assets and this README
progress.json          the source of truth for stars and languages
```

Puzzle inputs are not committed, because Advent of Code asks people not to share them.

</details>

## 🧠 How I work through a puzzle

1. Read the whole puzzle and write the model in `NOTES.md` before coding.
2. Test on the example, then on the real input.
3. After both stars, read other approaches on [r/adventofcode](https://www.reddit.com/r/adventofcode/) and note one thing I learned.

## 📚 Past years (practice)

| Year | Stars |
|:----:|:-----:|
{past_rows}

## 🔗 Find me

[![GitHub](https://img.shields.io/badge/GitHub-TheJaiv-181717?style=for-the-badge&logo=github)](https://github.com/TheJaiv)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-thejaiv-0A66C2?style=for-the-badge&logo=linkedin)](https://linkedin.com/in/thejaiv)
[![Codeforces](https://img.shields.io/badge/Codeforces-thejaiv-1F8ACB?style=for-the-badge&logo=codeforces)](https://codeforces.com/profile/thejaiv)
[![LeetCode](https://img.shields.io/badge/LeetCode-thejaiv-FFA116?style=for-the-badge&logo=leetcode&logoColor=white)](https://leetcode.com/u/thejaiv)

<br>

<div align="center">
<img src="assets/footer.svg" alt="Keep the streak alive" width="100%">
</div>
"""


def write(name, content):
    with open(os.path.join(ASSETS, name), "w") as f:
        f.write(content)


if __name__ == "__main__":
    write("banner.svg", make_banner())
    write("calendar.svg", make_calendar())
    write("stats.svg", make_stats())
    write("tree.svg", make_tree())
    write("footer.svg", make_footer())
    with open(os.path.join(ROOT, "README.md"), "w") as f:
        f.write(make_readme())
    print(f"{TOTAL}/{MAXSTARS} stars, {CLEARED}/{NDAYS} days, streak {STREAK}; assets and README written")
