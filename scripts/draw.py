#!/usr/bin/env python3
"""Draws every SVG on the profile README.

Usage: python3 scripts/draw.py            (writes to ./assets)

Each drawing is a self-contained SVG: system fonts, no external resources,
animated with SMIL so it plays inside a GitHub <img>. Change the words or the
numbers here, run it, and commit what it writes.
"""
import math
import os
import sys

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
os.makedirs(OUT, exist_ok=True)

MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','Helvetica Neue',Helvetica,Arial,sans-serif"

COBALT = "#2E5BFF"
NAVY = "#0B1B2E"
AMBER = "#FFB020"
SPARK = "#FFC83D"   # amber that still reads on cobalt
INK = "#F5F8FF"


def n(x):
    s = f"{x:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


STYLE = f"""<style>
.m{{font-family:{MONO}}}
.s{{font-family:{SANS}}}
@media (prefers-reduced-motion:reduce){{
.pen{{display:none!important}}
.d{{stroke-dashoffset:0!important}}
.fd{{opacity:1!important}}
.gone{{display:none!important}}
}}
</style>"""


def head(w, h, title, desc):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'role="img" aria-labelledby="t d">\n<title id="t">{title}</title>\n<desc id="d">{desc}</desc>\n{STYLE}\n'
    )


def grid_defs(color, minor, major, prefix="g"):
    return (
        f'<pattern id="{prefix}1" width="20" height="20" patternUnits="userSpaceOnUse">'
        f'<path d="M20 0H0V20" fill="none" stroke="{color}" stroke-opacity="{minor}"/></pattern>'
        f'<pattern id="{prefix}2" width="100" height="100" patternUnits="userSpaceOnUse">'
        f'<path d="M100 0H0V100" fill="none" stroke="{color}" stroke-opacity="{major}"/></pattern>'
    )


def frame(w, h, ink="#fff", op=0.8, cols=6, rows="ABC"):
    """Inner border plus the zone letters and numbers a real drawing sheet has."""
    s = [f'<rect x="22" y="22" width="{w-44}" height="{h-44}" fill="none" stroke="{ink}" '
         f'stroke-opacity="{op}" stroke-width="1.5"/>']
    s.append(f'<g class="m" font-size="10" fill="{ink}" fill-opacity="{op*0.8:.2f}" text-anchor="middle" '
             f'stroke="{ink}" stroke-opacity="{op*0.6:.2f}">')
    cw = (w - 44) / cols
    for i in range(cols):
        cx = 22 + cw * (i + 0.5)
        s.append(f'<text x="{n(cx)}" y="16" stroke="none">{i+1}</text>')
        s.append(f'<text x="{n(cx)}" y="{h-7}" stroke="none">{i+1}</text>')
        if i:
            x = 22 + cw * i
            s.append(f'<path d="M{n(x)} 9V22M{n(x)} {h-22}V{h-9}"/>')
    rh = (h - 44) / len(rows)
    for i, ch in enumerate(rows):
        cy = 22 + rh * (i + 0.5) + 3.5
        s.append(f'<text x="11" y="{n(cy)}" stroke="none">{ch}</text>')
        s.append(f'<text x="{w-11}" y="{n(cy)}" stroke="none">{ch}</text>')
        if i:
            y = 22 + rh * i
            s.append(f'<path d="M9 {n(y)}H22M{w-22} {n(y)}H{w-9}"/>')
    s.append("</g>")
    return "".join(s)


# --------------------------------------------------------------------------
# Sheet 01: the hero. A plotter draws the wordmark.
# --------------------------------------------------------------------------

def build_hero():
    W, H = 1200, 600
    T = 22.0                      # one full loop, seconds
    CAP = 140                     # letter height
    TOP = 160                     # cap line; baseline lands on the 300 grid line
    BASE = TOP + CAP
    SW = 13                       # ink width

    # Monoline letters. Each letter: (width, [strokes]); arcs are (r, sweep, x, y).
    L = {
        "S": (84, [[("M", 84, 0), ("L", 35, 0), ("A", 35, 0, 35, 70), ("L", 49, 70),
                    ("A", 35, 1, 49, 140), ("L", 0, 140)]]),
        "E": (76, [[("M", 76, 0), ("L", 0, 0), ("L", 0, 140), ("L", 76, 140)],
                   [("M", 0, 70), ("L", 58, 70)]]),
        "P": (80, [[("M", 0, 140), ("L", 0, 0), ("L", 45, 0), ("A", 35, 1, 45, 70), ("L", 0, 70)]]),
        "B": (84, [[("M", 0, 140), ("L", 0, 0), ("L", 42, 0), ("A", 35, 1, 42, 70), ("L", 0, 70)],
                   [("M", 42, 70), ("L", 49, 70), ("A", 35, 1, 49, 140), ("L", 0, 140)]]),
        "U": (84, [[("M", 0, 0), ("L", 0, 98), ("A", 42, 0, 84, 98), ("L", 84, 0)]]),
        "I": (0, [[("M", 0, 0), ("L", 0, 140)]]),
        "L": (70, [[("M", 0, 0), ("L", 0, 140), ("L", 70, 140)]]),
        "D": (84, [[("M", 0, 140), ("L", 0, 0), ("L", 14, 0), ("A", 70, 1, 14, 140), ("L", 0, 140)]]),
    }
    word = "SEPBUILDS"
    gaps = [30, 30, 46, 30, 30, 30, 30, 30]      # wider between SEP and BUILDS
    total = sum(L[c][0] for c in word) + sum(gaps)
    x = (W - total) / 2
    left = x

    strokes = []        # dicts: d (abs path), start, end, length
    letter_x = {}
    for i, ch in enumerate(word):
        w, ss = L[ch]
        letter_x[i] = (x, x + w)
        for st in ss:
            d, length = [], 0.0
            px = py = None
            for seg in st:
                if seg[0] == "M":
                    px, py = x + seg[1], TOP + seg[2]
                    d.append(f"M{n(px)} {n(py)}")
                    start = (px, py)
                elif seg[0] == "L":
                    nx, ny = x + seg[1], TOP + seg[2]
                    length += math.hypot(nx - px, ny - py)
                    d.append(f"L{n(nx)} {n(ny)}")
                    px, py = nx, ny
                else:
                    r, sweep, ax, ay = seg[1], seg[2], x + seg[3], TOP + seg[4]
                    chord = math.hypot(ax - px, ay - py)
                    length += r * 2 * math.asin(min(1, chord / (2 * r)))
                    d.append(f"A{r} {r} 0 0 {sweep} {n(ax)} {n(ay)}")
                    px, py = ax, ay
            strokes.append({"d": "".join(d), "start": start, "end": (px, py), "len": length})
        x += w + (gaps[i] if i < len(gaps) else 0)
    right = x
    cx = (left + right) / 2

    # The pen follows one continuous path: every stroke, joined by pen-up travel.
    pen, cum = [], 0.0
    prev = None
    for st in strokes:
        if prev is None:
            pen.append(st["d"])
        else:
            cum += math.hypot(st["start"][0] - prev[0], st["start"][1] - prev[1])
            pen.append("L" + st["d"][1:])
        st["a"] = cum
        cum += st["len"]
        st["b"] = cum
        prev = st["end"]
    l_draw = cum
    status = (1009, 565)           # the pen parks on the STATUS light in the title block
    l_glide = math.hypot(status[0] - prev[0], status[1] - prev[1])
    pen.append(f"L{status[0]} {status[1]}")
    pen_path = "".join(pen)

    T0, T1, T2 = 1.0, 5.4, 6.1     # pen down, last stroke done, parked

    def kt(sec):
        return f"{sec / T:.4f}"

    def at(length):
        return T0 + (T1 - T0) * length / l_draw

    def draw(a, b):
        return (f'<animate attributeName="stroke-dashoffset" dur="{n(T)}s" repeatCount="indefinite" '
                f'values="1.01;1.01;0;0" keyTimes="0;{kt(a)};{kt(b)};1"/>')

    def fade(a, b):
        return (f'<animate attributeName="opacity" dur="{n(T)}s" repeatCount="indefinite" '
                f'values="0;0;1;1" keyTimes="0;{kt(a)};{kt(b)};1"/>')

    D = 'class="d" pathLength="1" stroke-dasharray="1 2"'

    o = [head(W, H, "SepBuilds",
              "A blueprint sheet. A plotter draws the word SEPBUILDS. Sepehr Behmanesh, software engineer. "
              "I build software and AI agents, and I teach people to use them.")]
    o.append("<defs>")
    o.append('<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#3160FF"/>'
             '<stop offset="1" stop-color="#1F46DE"/></linearGradient>')
    o.append('<radialGradient id="glow" cx=".5" cy=".38" r=".7"><stop offset="0" stop-color="#fff" stop-opacity=".10"/>'
             '<stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>')
    o.append(grid_defs("#fff", 0.07, 0.15))
    o.append(f'<clipPath id="in"><rect x="22" y="22" width="{W-44}" height="{H-44}"/></clipPath>')
    o.append("</defs>\n")
    o.append(f'<rect width="{W}" height="{H}" rx="18" fill="url(#bg)"/>')
    o.append(f'<g clip-path="url(#in)"><rect width="{W}" height="{H}" fill="url(#g1)"/>'
             f'<rect width="{W}" height="{H}" fill="url(#g2)"/><rect width="{W}" height="{H}" fill="url(#glow)"/></g>')
    o.append(frame(W, H))
    o.append("\n")

    # Notes on their shoulders (static, always readable)
    e0, e1 = letter_x[1]
    d0, d1 = letter_x[7]
    ltx, lty = (e0 + e1) / 2, TOP - SW / 2 - 5
    rtx, rty = (d0 + d1) / 2 - 6, TOP - SW / 2 - 5
    o.append(f'<g fill="{INK}" class="m">'
             f'<text x="62" y="84" font-size="21" font-weight="700" letter-spacing="2.5">SEPEHR BEHMANESH</text>'
             f'<text x="62" y="110" font-size="14.5" letter-spacing="1.6" fill-opacity=".86">SOFTWARE ENGINEER · EECS, UC BERKELEY ’24</text>'
             f'<text x="1138" y="84" font-size="21" font-weight="700" letter-spacing="2.5" text-anchor="end">SOFTWARE · AI AGENTS · AUTOMATION</text>'
             f'<text x="1138" y="110" font-size="14.5" letter-spacing="1.6" text-anchor="end" fill-opacity=".86">WEB · MOBILE · BACKEND</text>'
             f'</g>')
    o.append(f'<path d="M62 124H{n(ltx-22)}M1138 124H{n(rtx+22)}" stroke="{INK}" stroke-width="1.5" fill="none"/>')
    o.append("\n")

    # Everything the plotter draws, faded out together at the end of the loop
    o.append(f'<g class="fd"><animate attributeName="opacity" dur="{n(T)}s" repeatCount="indefinite" '
             f'values="1;1;0;0" keyTimes="0;{kt(20.3)};{kt(21.1)};1"/>')
    # construction guides
    o.append(f'<g stroke="{INK}" stroke-opacity=".5" stroke-width="1" fill="none">'
             f'<path {D} d="M96 {TOP}H1104">{draw(0.3, 1.0)}</path>'
             f'<path {D} d="M96 {BASE}H1104">{draw(0.45, 1.15)}</path></g>')
    # leaders
    o.append(f'<g stroke="{INK}" stroke-width="1.5" fill="none">'
             f'<path {D} d="M{n(ltx-22)} 124L{n(ltx)} {n(lty)}">{draw(6.1, 6.5)}</path>'
             f'<path {D} d="M{n(rtx+22)} 124L{n(rtx)} {n(rty)}">{draw(6.3, 6.7)}</path></g>')
    o.append(f'<circle class="fd" cx="{n(ltx)}" cy="{n(lty)}" r="3.5" fill="{INK}">{fade(6.5, 6.6)}</circle>'
             f'<circle class="fd" cx="{n(rtx)}" cy="{n(rty)}" r="3.5" fill="{INK}">{fade(6.7, 6.8)}</circle>')
    # the wordmark
    o.append(f'\n<g stroke="{INK}" stroke-width="{SW}" stroke-linecap="round" stroke-linejoin="round" fill="none">')
    for st in strokes:
        o.append(f'<path {D} d="{st["d"]}">{draw(at(st["a"]), at(st["b"]))}</path>')
    o.append("</g>\n")
    # dimension: FULL STACK, from front end to back end
    xl, xr, dy = left - SW / 2, right + SW / 2, 352
    o.append(f'<g stroke="{INK}" stroke-width="1.25" fill="none">'
             f'<path {D} d="M{n(xl)} {BASE+18}V{dy+14}">{draw(5.5, 5.8)}</path>'
             f'<path {D} d="M{n(xr)} {BASE+18}V{dy+14}">{draw(5.5, 5.8)}</path>'
             f'<path {D} d="M{n(cx-96)} {dy}H{n(xl+2)}">{draw(5.7, 6.2)}</path>'
             f'<path {D} d="M{n(cx+96)} {dy}H{n(xr-2)}">{draw(5.7, 6.2)}</path></g>')
    o.append(f'<g class="fd" fill="{INK}">{fade(6.15, 6.35)}'
             f'<path d="M{n(xl)} {dy}l15 -5v10zM{n(xr)} {dy}l-15 -5v10z"/>'
             f'<text class="m" x="{n(cx)}" y="{dy+6}" font-size="18" font-weight="700" letter-spacing="5" text-anchor="middle">FULL STACK</text>'
             f'<text class="m" x="{n(xl+10)}" y="{dy+30}" font-size="12.5" letter-spacing="2" fill-opacity=".86">FRONT END</text>'
             f'<text class="m" x="{n(xr-10)}" y="{dy+30}" font-size="12.5" letter-spacing="2" text-anchor="end" fill-opacity=".86">BACK END</text>'
             f'</g>')
    o.append("</g>\n")

    # Tagline (static)
    o.append(f'<g class="s" fill="{INK}" font-size="38" font-weight="800" letter-spacing="-.5">'
             f'<text x="60" y="478">I build software and AI agents.</text>'
             f'<text x="60" y="526" fill-opacity=".82">And I teach people to use them.</text></g>\n')

    # Title block (static), bottom right corner of the frame
    bx, by, bw = 800, 418, 378
    mid = bx + bw / 2
    o.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="160" fill="#1A3FD0" fill-opacity=".92"/>')
    o.append(f'<path d="M{bx} {by}H{bx+bw}M{bx} {by}V578M{bx} {by+52}H{bx+bw}M{bx} {by+88}H{bx+bw}M{bx} {by+124}H{bx+bw}'
             f'M{n(mid)} {by+52}V578" stroke="{INK}" stroke-width="1.25" fill="none" stroke-opacity=".9"/>')

    def cell(x0, y0, label, value, size=14):
        return (f'<text x="{n(x0+12)}" y="{y0+13}" font-size="8.5" letter-spacing="1.6" fill-opacity=".72">{label}</text>'
                f'<text x="{n(x0+12)}" y="{y0+29}" font-size="{size}" font-weight="700" letter-spacing=".6">{value}</text>')

    o.append(f'<g class="m" fill="{INK}">'
             f'<text x="{bx+12}" y="{by+16}" font-size="8.5" letter-spacing="1.6" fill-opacity=".72">PROJECT</text>'
             f'<text x="{bx+12}" y="{by+40}" font-size="18" font-weight="700" letter-spacing=".8">SEPBUILDS · github.com/Sep26</text>'
             + cell(bx, by + 52, "DRAWN BY", "SEPEHR B.")
             + cell(mid, by + 52, "ROLE", "SOFTWARE ENGINEER", 13)
             + cell(bx, by + 88, "SCALE", "1:1")
             + cell(mid, by + 88, "SHEET", "01 OF 03")
             + cell(bx, by + 124, "REV", "2026.12")
             + cell(mid, by + 124, "STATUS", "&#160;&#160;BUILDING")
             + "</g>")
    o.append(f'<circle class="fd" cx="{status[0]}" cy="{status[1]}" r="5" fill="{SPARK}">'
             f'<animate attributeName="opacity" dur="1.6s" repeatCount="indefinite" values="1;1;.2;1" keyTimes="0;.5;.75;1"/></circle>\n')

    # The plotter head: a crosshair that rides the pen path
    p1 = l_draw / (l_draw + l_glide)
    o.append(f'<g clip-path="url(#in)"><g class="pen" opacity="0">'
             f'<animate attributeName="opacity" dur="{n(T)}s" repeatCount="indefinite" values="0;0;1;1;0;0" '
             f'keyTimes="0;{kt(T0-0.25)};{kt(T0)};{kt(T2)};{kt(T2+0.6)};1"/>'
             f'<animateMotion dur="{n(T)}s" repeatCount="indefinite" calcMode="linear" '
             f'keyPoints="0;0;{p1:.4f};1;1" keyTimes="0;{kt(T0)};{kt(T1)};{kt(T2)};1" path="{pen_path}"/>'
             f'<path d="M-1300 0H1300M0 -700V700" stroke="{SPARK}" stroke-opacity=".6" fill="none"/>'
             f'<circle r="10" fill="none" stroke="{SPARK}" stroke-width="2"/><circle r="3" fill="{SPARK}"/>'
             f'</g></g>\n')
    o.append("</svg>\n")
    open(os.path.join(OUT, "hero.svg"), "w").write("".join(o))
    return {"total_len": round(l_draw), "left": left, "right": right}


# --------------------------------------------------------------------------
# Sheet 02: results, drawn to scale
# --------------------------------------------------------------------------

def build_numbers():
    W, H = 1200, 724
    SOFT = "#9DB2EA"
    BAR_X, BAR_W, BAR_H = 60, 1080, 46

    o = [head(W, H, "Results, drawn to scale",
              "A query cut from 30.8 seconds to 11 milliseconds with one covering index. A reboot of 50 routers cut from "
              "2.5 hours to 5 minutes. About 900 cellular routers on one fleet platform. 6 production internal web apps, "
              "nearly all as the sole engineer. 5,000+ automated checks, grown from near zero. 10 AI agents deployed "
              "across 5 departments.")]
    o.append("<defs>")
    o.append(f'<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0D2036"/>'
             f'<stop offset="1" stop-color="#081424"/></linearGradient>')
    o.append(grid_defs("#6F8DFF", 0.09, 0.17))
    o.append(f'<clipPath id="in"><rect x="22" y="22" width="{W-44}" height="{H-44}"/></clipPath>')
    o.append(f'<linearGradient id="bar" x1="0" x2="1"><stop offset="0" stop-color="#2E5BFF"/><stop offset="1" stop-color="#4B74FF"/></linearGradient>')
    o.append('<linearGradient id="band" x1="0" x2="1"><stop offset="0" stop-color="#000"/><stop offset=".85" stop-color="#fff"/>'
             '<stop offset="1" stop-color="#fff"/></linearGradient>')
    o.append('<pattern id="dim" x="60" y="528" width="10" height="10" patternUnits="userSpaceOnUse"><circle cx="5" cy="5" r="2.3" fill="#3D63F0"/></pattern>')
    o.append('<pattern id="lit" x="60" y="528" width="10" height="10" patternUnits="userSpaceOnUse"><circle cx="5" cy="5" r="2.9" fill="#E8EEFF"/></pattern>')
    o.append('<mask id="sweep" maskUnits="userSpaceOnUse" x="60" y="528" width="600" height="150">'
             '<rect class="gone" x="-140" y="528" width="200" height="150" fill="url(#band)">'
             '<animate attributeName="x" dur="4.2s" repeatCount="indefinite" values="-140;660;660" keyTimes="0;.8;1"/></rect></mask>')
    o.append("</defs>\n")
    o.append(f'<rect width="{W}" height="{H}" rx="18" fill="url(#bg)"/>')
    o.append(f'<g clip-path="url(#in)"><rect width="{W}" height="{H}" fill="url(#g1)"/><rect width="{W}" height="{H}" fill="url(#g2)"/></g>')
    o.append(frame(W, H, ink="#C9D6FF", op=0.7, rows="ABCD"))
    o.append("\n")

    o.append(f'<text class="m" x="60" y="72" font-size="13.5" letter-spacing="3" fill="{SOFT}">SHEET 02 · ALL FIGURES FROM SHIPPED WORK</text>')
    o.append(f'<text class="s" x="60" y="116" font-size="38" font-weight="800" letter-spacing="-.5" fill="{INK}">Results, drawn to scale.</text>\n')

    def block(y, label, before, after, after_w, note, delay):
        """A before bar and an after bar on one shared scale."""
        ya = y + 16 + BAR_H + 12
        s = [f'<text class="m" x="60" y="{y}" font-size="14" letter-spacing="2.4" fill="{SOFT}">{label}</text>']
        s.append(f'<rect x="{BAR_X}" y="{y+16}" width="{BAR_W}" height="{BAR_H}" rx="3" fill="url(#bar)"/>')
        s.append(f'<text class="m" x="{BAR_X+18}" y="{y+16+29}" font-size="13.5" letter-spacing="2.4" fill="{INK}" fill-opacity=".85">BEFORE</text>')
        s.append(f'<text class="s" x="{BAR_X+BAR_W-18}" y="{y+16+33}" font-size="30" font-weight="800" fill="{INK}" text-anchor="end">{before}</text>')
        # the after bar, true to scale
        s.append(f'<rect x="{BAR_X}" y="{ya}" width="{n(after_w)}" height="{BAR_H}" fill="{AMBER}"/>')
        # a dashed ghost of the before bar that collapses onto it
        s.append(f'<rect x="{BAR_X}" y="{ya}" width="{n(after_w)}" height="{BAR_H}" fill="none" stroke="{AMBER}" stroke-width="1.5" '
                 f'stroke-dasharray="7 6" opacity="0">'
                 f'<animate attributeName="width" begin="{delay}s" dur="8s" repeatCount="indefinite" values="{BAR_W};{BAR_W};{n(after_w)};{n(after_w)}" '
                 f'keyTimes="0;.08;.34;1" calcMode="spline" keySplines="0 0 1 1;.65 0 .2 1;0 0 1 1"/>'
                 f'<animate attributeName="opacity" begin="{delay}s" dur="8s" repeatCount="indefinite" values="0;.85;.85;0;0" keyTimes="0;.05;.36;.46;1"/></rect>')
        tx = BAR_X + after_w + 22
        s.append(f'<text x="{n(tx)}" y="{ya+33}" fill="{INK}">'
                 f'<tspan class="s" font-size="30" font-weight="800" fill="{AMBER}">{after}</tspan>'
                 f'<tspan class="m" dx="14" font-size="13.5" letter-spacing="2.4" fill-opacity=".85">AFTER</tspan>'
                 f'<tspan class="s" dx="20" font-size="16" font-style="italic" fill="{SOFT}">{note}</tspan></text>')
        return "".join(s), ya

    b1, ya1 = block(162, "QUERY TIME · FIXED WITH ONE COVERING INDEX", "30.8 s", "11 ms",
                    1.5, "That hairline on the left is the whole bar.", 0.8)
    o.append(b1)
    # a ping so the eye finds the hairline
    o.append(f'<circle class="gone" cx="{BAR_X+0.75}" cy="{ya1+BAR_H/2}" r="4" fill="none" stroke="{AMBER}" stroke-width="2" opacity="0">'
             f'<animate attributeName="r" dur="2.4s" repeatCount="indefinite" values="3;20"/>'
             f'<animate attributeName="opacity" dur="2.4s" repeatCount="indefinite" values=".95;0"/></circle>\n')
    b2, _ = block(332, "REBOOTING 50 ROUTERS", "2.5 hours", "5 minutes", BAR_W * 5 / 150, "", 1.6)
    o.append(b2)
    o.append("\n")

    # The fleet: 60 x 15 = 900 dots, one per router, swept left to right
    o.append(f'<text class="m" x="60" y="512" font-size="14" letter-spacing="2.4" fill="{SOFT}">ABOUT 900 CELLULAR ROUTERS, ONE FLEET PLATFORM · ONE DOT EACH</text>')
    o.append('<rect x="60" y="528" width="600" height="150" fill="url(#dim)"/>')
    o.append('<rect x="60" y="528" width="600" height="150" fill="url(#lit)" mask="url(#sweep)"/>\n')

    o.append(f'<path d="M700 500V680" stroke="{SOFT}" stroke-opacity=".45"/>')
    rows = [
        ("6", "production internal web apps", "nearly all as the sole engineer"),
        ("5,000+", "automated checks", "grown from near zero"),
        ("10", "AI agents deployed", "across 5 departments"),
    ]
    for i, (num, a, b) in enumerate(rows):
        y = 556 + i * 58
        o.append(f'<text class="s" x="884" y="{y}" font-size="40" font-weight="800" fill="{INK}" text-anchor="end" letter-spacing="-.5">{num}</text>'
                 f'<text class="s" x="904" y="{y-19}" font-size="16" font-weight="600" fill="{INK}">{a}</text>'
                 f'<text class="s" x="904" y="{y+1}" font-size="14.5" fill="{SOFT}">{b}</text>')
    o.append("\n</svg>\n")
    open(os.path.join(OUT, "numbers.svg"), "w").write("".join(o))


# --------------------------------------------------------------------------
# Sheet 03: two doors, drawn the way a floor plan draws them
# --------------------------------------------------------------------------

def build_door(name, side, tag, title, lines, cta, bg0, bg1, grid, pill_fill, pill_text, light, alt):
    W, H = 590, 350
    R = 160                       # leaf length
    wy = 51                       # wall centre line
    if side == "right":           # door sits against the right edge
        hx, tip, sweep, rot = W - R, W, 1, 90
        wall = f"M0 {wy-7}H{hx}M0 {wy+7}H{hx}M{hx} {wy-11}V{wy+11}"
        hatch_x, hatch_w = 0, hx
        tx = 40
        tagx = hx + 78
    else:                         # door sits against the left edge
        hx, tip, sweep, rot = R, 0, 0, -90
        wall = f"M{hx} {wy-7}H{W}M{hx} {wy+7}H{W}M{hx} {wy-11}V{wy+11}"
        hatch_x, hatch_w = hx, W - hx
        tx = 196
        tagx = hx - 78
    DUR = "8s"
    KT = "0;.1;.3;.74;.92;1"

    o = [head(W, H, title, alt)]
    o.append("<defs>")
    o.append(f'<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{bg0}"/><stop offset="1" stop-color="{bg1}"/></linearGradient>')
    o.append(grid_defs(grid[0], grid[1], grid[2]))
    o.append(f'<pattern id="h" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
             f'<path d="M0 0V8" stroke="{INK}" stroke-opacity=".55" stroke-width="1.5"/></pattern>')
    o.append(f'<clipPath id="r"><rect width="{W}" height="{H}" rx="16"/></clipPath>')
    o.append("</defs>\n")
    o.append(f'<g clip-path="url(#r)"><rect width="{W}" height="{H}" fill="url(#bg)"/>'
             f'<rect width="{W}" height="{H}" fill="url(#g1)"/><rect width="{W}" height="{H}" fill="url(#g2)"/>')
    # wall
    o.append(f'<rect x="{hatch_x}" y="{wy-7}" width="{hatch_w}" height="14" fill="url(#h)"/>')
    o.append(f'<path d="{wall}" stroke="{INK}" stroke-width="2" fill="none"/>')
    # swing: the light that comes through, the arc, the leaf
    o.append(f'<path d="M{hx} {wy}L{tip} {wy}A{R} {R} 0 0 {sweep} {hx} {wy+R}Z" fill="{light[0]}" opacity="{light[1]}">'
             f'<animate attributeName="opacity" dur="{DUR}" repeatCount="indefinite" values="0;0;{light[1]};{light[1]};0;0" keyTimes="{KT}"/></path>')
    o.append(f'<path d="M{tip} {wy}A{R} {R} 0 0 {sweep} {hx} {wy+R}" fill="none" stroke="{INK}" stroke-width="1.5" stroke-dasharray="5 6" stroke-opacity=".9"/>')
    lx = hx if side == "right" else 0
    o.append(f'<g transform="rotate({rot} {hx} {wy})"><rect x="{lx}" y="{wy-3.5}" width="{R}" height="7" rx="1.5" fill="{INK}"/>'
             f'<animateTransform attributeName="transform" type="rotate" dur="{DUR}" repeatCount="indefinite" calcMode="spline" '
             f'values="0 {hx} {wy};0 {hx} {wy};{rot} {hx} {wy};{rot} {hx} {wy};0 {hx} {wy};0 {hx} {wy}" keyTimes="{KT}" '
             f'keySplines="0 0 1 1;.5 0 .2 1;0 0 1 1;.5 0 .2 1;0 0 1 1"/></g>')
    o.append(f'<circle cx="{hx}" cy="{wy}" r="6" fill="{SPARK}" stroke="{bg0}" stroke-width="2"/>')
    # door tag, the way plans number their doors
    o.append(f'<circle cx="{tagx}" cy="{wy+72}" r="19" fill="none" stroke="{INK}" stroke-width="1.5"/>'
             f'<text class="m" x="{tagx}" y="{wy+77.5}" font-size="15" font-weight="700" fill="{INK}" text-anchor="middle">{tag}</text>')
    o.append("</g>\n")
    # words
    o.append(f'<text class="m" x="{tx}" y="118" font-size="13.5" letter-spacing="3" fill="{INK}" fill-opacity=".8">DOOR {tag}</text>')
    o.append(f'<text class="s" x="{tx}" y="170" font-size="42" font-weight="800" letter-spacing="-.8" fill="{INK}">{title}</text>')
    for i, ln in enumerate(lines):
        o.append(f'<text class="s" x="{tx}" y="{206+i*25}" font-size="18" fill="{INK}" fill-opacity=".9">{ln}</text>')
    pw = 44 + len(cta) * 10.6
    o.append(f'<rect x="{tx}" y="266" width="{n(pw)}" height="52" rx="26" fill="{pill_fill}"/>'
             f'<text class="s" x="{n(tx+pw/2)}" y="299" font-size="19" font-weight="700" fill="{pill_text}" text-anchor="middle">{cta}</text>')
    o.append("\n</svg>\n")
    open(os.path.join(OUT, name), "w").write("".join(o))


# --------------------------------------------------------------------------
# Footer strip
# --------------------------------------------------------------------------

def build_footer():
    W, H = 1200, 96
    o = [head(W, H, "End of drawing", "Do not scale this drawing. Scale the product.")]
    o.append("<defs>")
    o.append('<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#3160FF"/><stop offset="1" stop-color="#1F46DE"/></linearGradient>')
    o.append(grid_defs("#fff", 0.07, 0.15))
    o.append(f'<clipPath id="r"><rect width="{W}" height="{H}" rx="16"/></clipPath>')
    o.append("</defs>\n")
    o.append(f'<g clip-path="url(#r)"><rect width="{W}" height="{H}" fill="url(#bg)"/><rect width="{W}" height="{H}" fill="url(#g1)"/></g>')
    # scale bar
    x0, y0, seg = 48, 40, 44
    for i in range(4):
        fill = INK if i % 2 == 0 else "none"
        o.append(f'<rect x="{x0+i*seg}" y="{y0}" width="{seg}" height="9" fill="{fill}" stroke="{INK}" stroke-width="1.25"/>')
    o.append(f'<g class="m" font-size="11" fill="{INK}" text-anchor="middle">')
    for i in range(5):
        o.append(f'<text x="{x0+i*seg}" y="{y0+26}">{i}</text>')
    o.append("</g>")
    o.append(f'<text class="m" x="{x0}" y="{y0-9}" font-size="10" letter-spacing="2" fill="{INK}" fill-opacity=".8">SCALE 1:1</text>')
    o.append(f'<text class="m" x="{W/2+40:.0f}" y="55" font-size="19" font-weight="700" letter-spacing="3.5" fill="{INK}" text-anchor="middle">'
             f'DO NOT SCALE THIS DRAWING. SCALE THE PRODUCT.</text>')
    o.append(f'<text class="m" x="{W-48}" y="54" font-size="11" letter-spacing="2" fill="{INK}" fill-opacity=".8" text-anchor="end">END OF DRAWING</text>')
    o.append("\n</svg>\n")
    open(os.path.join(OUT, "footer.svg"), "w").write("".join(o))



# --------------------------------------------------------------------------
# Link tags under the hero
# --------------------------------------------------------------------------

def build_button(name, label, primary=False):
    w = max(58, round(len(label) * 9.7 + 40))
    fill = COBALT if primary else NAVY
    stroke = "#6F8DFF" if primary else COBALT
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} 40" width="{w}" height="40" role="img" aria-label="{label}">'
         f'<title>{label}</title>'
         f'<rect x=".75" y=".75" width="{w-1.5}" height="38.5" rx="7" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'
         f'<text x="{w/2}" y="25" font-family="{MONO}" font-size="13.5" font-weight="700" letter-spacing="1.6" '
         f'fill="{INK}" text-anchor="middle">{label}</text></svg>\n']
    open(os.path.join(OUT, name), "w").write("".join(o))


info = build_hero()
build_numbers()
build_door("door-teach.svg", "right", "01", "I teach you.",
           ["1:1 sessions and team workshops.", "ChatGPT, Claude, Claude Code, Codex, Gemini."],
           "Book a session  →", "#3160FF", "#2148E2", ("#fff", 0.07, 0.15), INK, "#1E46DC", ("#fff", ".2"),
           "Door 01. I teach you. 1:1 sessions and team workshops on ChatGPT, Claude, Claude Code, Codex and Gemini. Book a session.")
build_door("door-build.svg", "left", "02", "I build it for you.",
           ["AI agents, automations, websites,", "CRMs and internal tools."],
           "Free 15 minute call  →", "#0D2036", "#081424", ("#6F8DFF", 0.09, 0.17), COBALT, "#FFFFFF", ("#2E5BFF", ".5"),
           "Door 02. I build it for you. AI agents, automations, websites, CRMs and internal tools. Book a free 15 minute call.")
build_footer()
build_button("btn-site.svg", "SEPBUILDS.COM", primary=True)
build_button("btn-work.svg", "WORK")
build_button("btn-linkedin.svg", "LINKEDIN")
build_button("btn-x.svg", "X")
build_button("btn-instagram.svg", "INSTAGRAM")
build_button("btn-tiktok.svg", "TIKTOK")
print(info)
for f in sorted(os.listdir(OUT)):
    print(f, os.path.getsize(os.path.join(OUT, f)))
