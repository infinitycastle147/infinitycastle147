#!/usr/bin/env python3
"""Generates the animated SVG panels used by README.md (dark + light variants).

Run from the repo root:  python3 tools/build_visuals.py
GitHub renders SVG <img> with CSS animations but no scripts, so everything here is
declarative SVG + CSS. A prefers-reduced-motion block disables all motion.
"""
import math, os, glob
from xml.sax.saxutils import escape
from xml.dom import minidom

OUT = os.path.join(os.path.dirname(__file__), '..', 'assets')
FONT = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"
CW = 0.62  # monospace glyph width as a fraction of font size (conservative)

PAL = {
    'dark':  dict(bg='#0d1117', grid='#18202b', ink='#e6edf3', mut='#8b949e', a='#2dd4bf',
                  b='#f59e0b', r='#f87171', card='#111823', line='#30363d'),
    'light': dict(bg='#ffffff', grid='#eaeef2', ink='#1f2328', mut='#57606a', a='#0f9d8f',
                  b='#b45309', r='#cf222e', card='#f6f8fa', line='#d0d7de'),
}

BASE_CSS = (
    "text{font-family:%s}"
    ".blink{animation:blink 1.1s steps(1) infinite}"
    ".pulse{animation:pulse 2s ease-in-out infinite;transform-box:fill-box;transform-origin:center}"
    ".flow{stroke-dasharray:6 4;animation:flow 1s linear infinite}"
    ".draw{animation:draw 3s ease-out .4s backwards}"
    ".dotin{animation:dotin .35s ease-out backwards}"
    ".bar{transform-box:fill-box;transform-origin:center;animation:bar 1.3s ease-in-out infinite}"
    ".grow{transform-box:fill-box;transform-origin:left center;animation:grow 4s linear infinite}"
    ".typed{transform-box:fill-box;transform-origin:left center;animation:typed 5s steps(12) infinite}"
    ".cyc{fill-opacity:0;animation:cyc 4s linear infinite}"
    ".hl{animation:hl 10s linear infinite}"
    "@keyframes blink{50%%{opacity:0}}"
    "@keyframes pulse{0%%,100%%{opacity:1;transform:scale(1)}50%%{opacity:.3;transform:scale(1.6)}}"
    "@keyframes flow{to{stroke-dashoffset:-10}}"
    "@keyframes dotin{from{opacity:0}}"
    "@keyframes bar{0%%,100%%{transform:scaleY(.35)}50%%{transform:scaleY(1)}}"
    "@keyframes grow{0%%{transform:scaleX(0)}90%%,100%%{transform:scaleX(1)}}"
    "@keyframes typed{0%%{transform:scaleX(0)}60%%,100%%{transform:scaleX(1)}}"
    "@keyframes cyc{0%%,24%%{fill-opacity:.32}25%%,100%%{fill-opacity:0}}"
    "@media (prefers-reduced-motion:reduce){*{animation:none !important}"
    ".typed,.grow{transform:none !important}}"
) % FONT


def tw(s, size, ls=0):
    return len(s) * (CW * size + ls)


def wrap(s, width, size):
    lines, cur = [], ''
    for w in s.split():
        t = (cur + ' ' + w).strip()
        if tw(t, size) <= width:
            cur = t
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    return lines


def T(x, y, s, size=14, fill='#fff', weight=400, anchor='start', ls=0, cls='', extra=''):
    a = f' text-anchor="{anchor}"' if anchor != 'start' else ''
    l = f' letter-spacing="{ls}"' if ls else ''
    c = f' class="{cls}"' if cls else ''
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}"'
            f'{a}{l}{c}{extra}>{escape(s)}</text>')


def R(x, y, w, h, fill='none', stroke='none', sw=1.5, r=0, op=None, cls='', extra=''):
    o = f' opacity="{op}"' if op is not None else ''
    c = f' class="{cls}"' if cls else ''
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="{sw}"{o}{c}{extra}/>')


def L(x1, y1, x2, y2, stroke, sw=1.5, dash='', cls='', op=None):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    c = f' class="{cls}"' if cls else ''
    o = f' opacity="{op}"' if op is not None else ''
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" stroke-width="{sw}"{d}{c}{o}/>'


def arrow(x1, y1, x2, y2, col, flow=True, sw=2):
    """Straight arrow with a head; shaft animates when flow=True."""
    ang = math.atan2(y2 - y1, x2 - x1)
    hx1, hy1 = x2 - 7 * math.cos(ang - .5), y2 - 7 * math.sin(ang - .5)
    hx2, hy2 = x2 - 7 * math.cos(ang + .5), y2 - 7 * math.sin(ang + .5)
    cls = ' class="flow"' if flow else ''
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{col}" stroke-width="{sw}"{cls}/>'
            f'<path d="M{hx1:.1f} {hy1:.1f} L{x2} {y2} L{hx2:.1f} {hy2:.1f}" fill="none" stroke="{col}" stroke-width="{sw}"/>')


def chip(x, y, s, size, c, stroke=None, fill=None, tcol=None, h=None, padx=10):
    w = tw(s, size) + 2 * padx
    h = h or size + 12
    out = R(x, y, w, h, fill or c['card'], stroke or c['line'], 1.2, r=h / 2)
    out += T(x + padx, y + h / 2 + size * 0.35, s, size, tcol or c['ink'])
    return out, w


def svg(w, h, body, c, title, desc, css=''):
    defs = (f'<defs><pattern id="g" width="30" height="30" patternUnits="userSpaceOnUse">'
            f'<path d="M30 0H0V30" fill="none" stroke="{c["grid"]}" stroke-width="1"/></pattern></defs>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-labelledby="t d"><title id="t">{escape(title)}</title>'
            f'<desc id="d">{escape(desc)}</desc><style>{BASE_CSS}{css}</style>{defs}'
            f'<rect width="{w}" height="{h}" fill="{c["bg"]}"/><rect width="{w}" height="{h}" fill="url(#g)"/>'
            f'{body}</svg>')


def frame(w, h, c, inset=14):
    return R(inset, inset, w - 2 * inset, h - 2 * inset, 'none', c['line'], 1.5, r=10)


def polylen(pts):
    return sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))


# ----------------------------------------------------------------------------- HERO
def hero(c):
    W, H = 900, 300
    b = frame(W, H, c)
    b += T(48, 64, 'CASE FILE No. 147', 13, c['b'], ls=3)
    b += f'<circle cx="262" cy="60" r="4.5" fill="{c["a"]}" class="pulse"/>'
    b += T(276, 64, 'STATUS: OPEN', 13, c['a'], ls=3)
    b += T(48, 130, 'infinitycastle147', 46, c['ink'], 700)
    cx = 48 + tw('infinitycastle147', 46) + 6
    b += R(cx, 98, 4, 36, c['a'], cls='blink')
    b += T(48, 170, 'Investigating problems.', 18, c['a'])
    b += T(48, 195, 'Building evidence-backed software.', 18, c['a'])
    # method ticker with a cycling highlight
    words = ['observe', 'hypothesise', 'test', 'measure', 'ship']
    x, css = 48, ''
    for i, wd in enumerate(words):
        b += T(x, 250, wd, 13, c['mut'], cls=f'hl h{i}')
        css += f'.h{i}{{animation-delay:{i*2}s}}'
        x += tw(wd, 13) + 8
        if i < 4:
            b += T(x, 250, '→', 13, c['line'])
            x += 22
    css += (f'@keyframes hl{{0%{{fill:{c["a"]};font-weight:700}}19%{{fill:{c["a"]};font-weight:700}}'
            f'20%,100%{{fill:{c["mut"]};font-weight:400}}}}')
    # divider + chart
    b += L(570, 46, 570, 254, c['line'], 1, '4 5')
    b += T(596, 64, 'FIG. 1  SIGNAL VS NOISE', 11, c['mut'], ls=2)
    X0, X1, Y0, Y1 = 596, 856, 232, 92
    b += L(X0, Y0, X1, Y0, c['mut'], 1.2) + L(X0, Y1 - 10, X0, Y0, c['mut'], 1.2)
    base = Y0 - 0.42 * (Y0 - Y1)
    b += L(X0, base, X1, base, c['b'], 1, '3 4') + T(X1, base - 7, 'baseline', 11, c['b'], anchor='end')
    norm = [(0, .12), (.12, .28), (.25, .2), (.38, .48), (.5, .42), (.62, .66), (.75, .78), (.88, .9), (1, 1)]
    pts = [(X0 + nx * (X1 - X0), Y0 - ny * (Y0 - Y1)) for nx, ny in norm]
    length = polylen(pts) + 4
    poly = ' '.join(f'{x:.1f},{y:.1f}' for x, y in pts)
    b += (f'<polyline points="{poly}" fill="none" stroke="{c["a"]}" stroke-width="2.6" stroke-linejoin="round" '
          f'stroke-linecap="round" stroke-dasharray="{length:.0f}" class="draw"/>')
    for i, (px, py) in enumerate(pts):
        d = 0.4 + 3 * (i / (len(pts) - 1))
        b += (f'<circle cx="{px:.1f}" cy="{py:.1f}" r="4.2" fill="{c["bg"]}" stroke="{c["a"]}" '
              f'stroke-width="2" class="dotin" style="animation-delay:{d:.2f}s"/>')
    b += (f'<g class="scan"><line x1="{X0}" y1="{Y1-10}" x2="{X0}" y2="{Y0}" stroke="{c["a"]}" '
          f'stroke-width="1" opacity=".55"/></g>')
    css += (f'@keyframes scan{{from{{transform:translateX(0)}}to{{transform:translateX({X1-X0}px)}}}}'
            f'.scan{{animation:scan 5s linear infinite}}@media (prefers-reduced-motion:reduce){{.scan{{display:none}}}}'
            f'@keyframes draw{{from{{stroke-dashoffset:{length:.0f}}}to{{stroke-dashoffset:0}}}}')
    return svg(W, H, b, c, 'Case file No. 147: infinitycastle147',
               'Investigating problems. Building evidence-backed software. Animated chart of a signal rising above a baseline.', css)


# --------------------------------------------------------------------------- METHOD
def method(c):
    W, H = 900, 262
    steps = [
        ('01', 'OBSERVE', 'Find the real problem, not the stated one'),
        ('02', 'HYPOTHESISE', 'Write down what I expect before coding'),
        ('03', 'TEST', 'Smallest test that could prove me wrong'),
        ('04', 'MEASURE', 'Numbers, not vibes: latency, accuracy, cost'),
        ('05', 'SHIP', 'Deploy it. Keep the evidence with the code.'),
    ]
    CWD, GAP, X0, Y0, CH = 148, 30, 20, 26, 164
    b = ''
    centers = []
    for i, (n, t, d) in enumerate(steps):
        x = X0 + i * (CWD + GAP)
        cx = x + CWD / 2
        centers.append(cx)
        b += R(x, Y0, CWD, CH, c['card'], c['line'], 1.5, r=9)
        b += T(x + 14, Y0 + 24, n, 12, c['b'], ls=1)
        s = c['a']
        ic = ''
        if i == 0:   # magnifier
            ic = (f'<circle cx="{cx-3}" cy="{Y0+58}" r="11" fill="none" stroke="{s}" stroke-width="2.2"/>'
                  f'<line x1="{cx+5}" y1="{Y0+66}" x2="{cx+14}" y2="{Y0+76}" stroke="{s}" stroke-width="2.6" stroke-linecap="round"/>')
        elif i == 1:  # hypothesis
            ic = (f'<circle cx="{cx}" cy="{Y0+60}" r="14" fill="none" stroke="{s}" stroke-width="2.2"/>'
                  + T(cx, Y0 + 66, '?', 18, s, 700, 'middle'))
        elif i == 2:  # flask
            ic = (f'<path d="M{cx-5} {Y0+44} v12 l-12 22 a3 3 0 0 0 3 4 h28 a3 3 0 0 0 3 -4 l-12 -22 v-12" fill="none" '
                  f'stroke="{s}" stroke-width="2.2" stroke-linejoin="round"/>'
                  f'<line x1="{cx-8}" y1="{Y0+44}" x2="{cx+8}" y2="{Y0+44}" stroke="{s}" stroke-width="2.2" stroke-linecap="round"/>'
                  f'<path d="M{cx-9} {Y0+70} h18" stroke="{c["b"]}" stroke-width="2.2"/>')
        elif i == 3:  # gauge
            ic = (f'<path d="M{cx-17} {Y0+76} A17 17 0 0 1 {cx+17} {Y0+76}" fill="none" stroke="{s}" stroke-width="2.2"/>'
                  f'<g class="needle"><line x1="{cx}" y1="{Y0+76}" x2="{cx+10}" y2="{Y0+62}" stroke="{c["b"]}" '
                  f'stroke-width="2.4" stroke-linecap="round"/></g><circle cx="{cx}" cy="{Y0+76}" r="3" fill="{c["b"]}"/>')
        else:         # ship: arrow up
            ic = (f'<path d="M{cx} {Y0+78} V{Y0+46} M{cx-9} {Y0+56} L{cx} {Y0+46} L{cx+9} {Y0+56}" fill="none" '
                  f'stroke="{s}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>'
                  f'<line x1="{cx-12}" y1="{Y0+84}" x2="{cx+12}" y2="{Y0+84}" stroke="{s}" stroke-width="2.2" stroke-linecap="round"/>')
        b += ic
        b += T(x + 14, Y0 + 112, t, 14, c['ink'], 700)
        for j, ln in enumerate(wrap(d, CWD - 28, 11.5)):
            b += T(x + 14, Y0 + 130 + j * 14, ln, 11.5, c['mut'])
        if i < 4:
            b += arrow(x + CWD + 4, Y0 + 70, x + CWD + GAP - 4, Y0 + 70, c['a'], True, 2)
    # loop-back circuit with a travelling dot
    yb = Y0 + CH + 26
    path = f'M{centers[4]:.0f} {Y0+CH} V{yb} H{centers[0]:.0f} V{Y0+CH}'
    b += f'<path d="{path}" fill="none" stroke="{c["a"]}" stroke-width="1.6" class="flow" opacity=".8"/>'
    b += (f'<path d="M{centers[0]-6:.0f} {Y0+CH+9} L{centers[0]:.0f} {Y0+CH+1} L{centers[0]+6:.0f} {Y0+CH+9}" fill="none" '
          f'stroke="{c["a"]}" stroke-width="1.8"/>')
    b += f'<circle r="4.5" fill="{c["b"]}" class="trav"/>'
    b += T(W / 2, yb + 18, 'ITERATE UNTIL THE DATA AGREES', 11, c['mut'], anchor='middle', ls=3)
    css = (f'.trav{{offset-path:path("{path}");offset-rotate:0deg;animation:trav 4s linear infinite}}'
           '@keyframes trav{from{offset-distance:0%}to{offset-distance:100%}}'
           '.needle{transform-box:view-box;animation:sway 3s ease-in-out infinite}'
           '@keyframes sway{0%,100%{transform:rotate(-18deg)}50%{transform:rotate(22deg)}}')
    css = css.replace('.needle{transform-box:view-box;', '.needle{')
    # needle pivots at its own base: set per-gauge origin
    gx = centers[3]
    css += f'.needle{{transform-origin:{gx:.0f}px {Y0+76}px}}'
    return svg(W, H, b, c, 'Method: observe, hypothesise, test, measure, ship',
               'Five-step loop: observe, hypothesise, test, measure, ship, then iterate until the data agrees.', css)


# ------------------------------------------------------------------ FEATURED CARDS
def ill_code(c):
    g = ''
    g += T(16, 20, 'ANY REPO', 10, c['mut'], ls=2)
    g += R(16, 28, 140, 150, c['card'], c['line'], 1.2, r=6)
    indents = [0, 0, 12, 12, 24, 12, 0, 12, 0]
    widths = [70, 50, 80, 60, 44, 66, 38, 56, 30]
    for i in range(9):
        y = 42 + i * 15
        if i == 4:
            g += R(22, y - 4, 128, 14, c['a'], op=.16, cls='pulse')
            g += R(28 + indents[i], y, widths[i], 6, c['a'], r=3)
        else:
            g += R(28 + indents[i], y, widths[i], 6, c['mut'], r=3, op=.45)
    g += T(190, 20, 'MAP', 10, c['mut'], ls=2)
    nodes = [(205, 72), (250, 52), (290, 90), (232, 124), (278, 154), (212, 168)]
    edges = [(0, 1), (1, 2), (0, 3), (1, 3), (3, 4), (2, 4), (3, 5), (0, 5)]
    for a_, b_ in edges:
        hot = (a_, b_) in [(3, 4), (1, 3)]
        g += L(*nodes[a_], *nodes[b_], c['a'] if hot else c['line'], 1.8 if hot else 1.4, cls='flow' if hot else '')
    for i, (nx, ny) in enumerate(nodes):
        if i == 3:
            g += f'<circle cx="{nx}" cy="{ny}" r="8" fill="{c["a"]}" class="pulse"/>'
        else:
            g += f'<circle cx="{nx}" cy="{ny}" r="6.5" fill="{c["card"]}" stroke="{c["mut"]}" stroke-width="1.5"/>'
    g += T(322, 20, 'ASK', 10, c['mut'], ls=2)
    g += R(322, 28, 128, 44, 'none', c['mut'], 1.2, r=8)
    g += R(332, 40, 90, 5, c['mut'], r=2.5, op=.55) + R(332, 52, 60, 5, c['mut'], r=2.5, op=.55)
    g += R(322, 84, 128, 94, c['a'], c['a'], 1.2, r=8, op=.1)
    for i, w_ in enumerate([100, 88, 104, 56]):
        g += R(332, 98 + i * 17, w_, 5, c['a'], r=2.5, cls='typed', extra=f' style="animation-delay:{i*.5}s"')
    g += arrow(160, 100, 184, 100, c['a']) + arrow(304, 118, 318, 118, c['a'])
    g += T(16, 212, 'FIG. 2  CODE → MAP → ANSWER', 11, c['mut'], ls=2)
    return g


def ill_reel(c):
    g = T(16, 20, 'PROMPT', 10, c['mut'], ls=2)
    g += R(16, 28, 190, 56, c['card'], c['line'], 1.2, r=8)
    g += R(28, 42, 140, 5, c['mut'], r=2.5, op=.55) + R(28, 56, 96, 5, c['mut'], r=2.5, op=.55)
    g += R(130, 53, 4, 12, c['a'], cls='blink')
    g += arrow(212, 56, 252, 56, c['a'])
    g += T(262, 20, 'REEL  ·  9:16', 10, c['mut'], ls=2)
    for i in range(3):
        x = 262 + i * 48
        hot = i == 2
        g += R(x, 28, 38, 68, c['card'], c['a'] if hot else c['line'], 1.5 if hot else 1.2, r=5)
        if hot:
            g += f'<path d="M{x+14} {50} L{x+14} {74} L{x+28} {62} Z" fill="{c["a"]}"/>'
        else:
            g += f'<circle cx="{x+19}" cy="{50}" r="7" fill="{c["mut"]}" opacity=".35"/>' + R(x + 7, 68, 24, 5, c['mut'], r=2, op=.35)
    g += T(16, 122, 'PIPELINE', 10, c['mut'], ls=2)
    for i, nm in enumerate(['SCRIPT', 'VISUALS', 'VOICE', 'RENDER']):
        x = 16 + i * 112
        g += R(x, 130, 96, 28, c['card'], c['line'], 1.2, r=7)
        g += R(x, 130, 96, 28, c['a'], r=7, cls='cyc', extra=f' style="animation-delay:{i}s"')
        g += T(x + 48, 148, nm, 12, c['ink'], 600, 'middle', ls=1)
        if i < 3:
            g += arrow(x + 98, 144, x + 110, 144, c['a'], True, 1.6)
    g += R(16, 172, 434, 6, c['line'], r=3) + R(16, 172, 434, 6, c['b'], r=3, cls='grow')
    g += T(16, 212, 'FIG. 3  PROMPT → PIPELINE → REEL', 11, c['mut'], ls=2)
    return g


def ill_video(c):
    g = T(16, 20, 'VIDEO LIBRARY  ·  1 FRAME EVERY 5 S', 10, c['mut'], ls=2)
    g += R(16, 30, 434, 20, c['card'], c['line'], 1.2, r=5)
    for i in range(21):
        x = 26 + i * 20.4
        g += L(x, 36, x, 44, c['b'], 1.6, op=.8)
    g += (f'<g class="sweep"><line x1="16" y1="26" x2="16" y2="56" stroke="{c["a"]}" stroke-width="2"/>'
          f'<path d="M10 24 L22 24 L16 33 Z" fill="{c["a"]}"/></g>')
    g += T(16, 84, 'QUERY', 10, c['mut'], ls=2)
    g += R(16, 90, 214, 28, 'none', c['a'], 1.5, r=14)
    g += T(28, 108, '"dog running in the park"', 12, c['ink'])
    g += arrow(236, 104, 262, 104, c['a'])
    g += T(272, 84, '512-D VECTOR', 10, c['mut'], ls=2)
    for i in range(24):
        h = 6 + 20 * abs(math.sin(i * 1.7) * math.cos(i * .6))
        g += R(272 + i * 7.4, 104 - h / 2, 4, h, c['a'], r=1.5, op=.85, cls='bar', extra=f' style="animation-delay:{(i%8)*.15:.2f}s"')
    g += T(16, 142, 'RANKED MOMENTS (SCHEMATIC)', 10, c['mut'], ls=2)
    for i, (ts, w_, op) in enumerate([('0:45', 300, 1), ('2:10', 210, .6), ('7:35', 140, .35)]):
        y = 152 + i * 18
        g += T(16, y + 10, f'#{i+1}  {ts}', 11, c['ink'])
        g += R(96, y + 1, 354, 10, c['line'], r=5, op=.6) + R(96, y + 1, w_, 10, c['a'], r=5, op=op)
    g += T(16, 218, 'FIG. 4  DESCRIBE IT → FIND IT', 11, c['mut'], ls=2)
    return g


FEATURED = [
    dict(n='001', name='code-buddy', q='How do you understand a codebase you did not write?',
         tags=['Next.js', 'Python', 'LLM'], status='LIVE DEMO', ill=ill_code,
         css='.sweep{}'),
    dict(n='002', name='reel-zero', q='Can one text prompt become a finished 60-second vertical video?',
         tags=['Next.js', 'Remotion', 'Supabase', 'Stripe'], status='LIVE DEMO', ill=ill_reel, css=''),
    dict(n='003', name='videosearch', q='Can you find a moment in your videos by describing it in plain English?',
         tags=['Python', 'CLIP', 'ONNX'], status='RUNS LOCALLY', ill=ill_video,
         css='.sweep{animation:sweep 6s ease-in-out infinite}@keyframes sweep{0%{transform:translateX(0)}'
             '55%,100%{transform:translateX(269px)}}@media (prefers-reduced-motion:reduce){.sweep{transform:translateX(269px)}}'),
]


def feature(f, c):
    W, H = 900, 300
    b = frame(W, H, c)
    b += T(48, 62, f'CASE {f["n"]}', 12, c['b'], ls=3)
    live = f['status'] == 'LIVE DEMO'
    sx = 48 + tw(f'CASE {f["n"]}', 12, 3) + 18
    b += f'<circle cx="{sx+4}" cy="58" r="4" fill="{c["a"] if live else c["mut"]}"' + (' class="pulse"' if live else '') + '/>'
    b += T(sx + 14, 62, f['status'], 12, c['a'] if live else c['mut'], ls=2)
    b += T(48, 112, f['name'], 32, c['ink'], 700)
    y = 150
    for ln in wrap(f['q'], 330, 16):
        b += T(48, y, ln, 16, c['ink'])
        y += 23
    x = 48
    for t in f['tags']:
        s, w = chip(x, 236, t, 12, c, stroke=c['a'], tcol=c['a'], h=26)
        b += s
        x += w + 8
    b += R(398, 34, 470, 232, c['bg'], c['line'], 1.2, r=8, op=.85)
    b += f'<g transform="translate(402,40)">{f["ill"](c)}</g>'
    return svg(W, H, b, c, f'Case {f["n"]}: {f["name"]}', f'{f["q"]} Diagram of how {f["name"]} works.', f['css'])


# ------------------------------------------------------------------- MINI CARDS
def m_keys(c):
    g = ''
    vals = [.1, .2, .15, .9, .3, .2, .85, .25, .1, .35, .2]
    for i, v in enumerate(vals):
        col = c['r'] if v > .7 else (c['b'] if v > .4 else c['a'])
        x = 6 + i * 36.4
        g += R(x, 8, 30, 32, col, col, 1.4, r=6, op=.22, cls='pulse' if v > .7 else '')
        g += R(x, 8, 30, 32, 'none', col, 1.4, r=6)
    for i, t in enumerate(['DIAGNOSE', 'PRESCRIBE', 'RE-MEASURE']):
        x = 40 + i * 120
        s, w = chip(x - 4, 60, t, 10, c, h=22, padx=9)
        g += s
        if i < 2:
            g += arrow(x + w, 71, x + 112 - 6 + 4, 71, c['a'], True, 1.5)
    return g


def m_form(c):
    g = R(6, 6, 56, 80, c['card'], c['line'], 1.4, r=4)
    for i in range(5):
        g += R(13, 16 + i * 13, 42 - (i % 2) * 12, 4, c['mut'], r=2, op=.5)
    ys = [10, 30, 50, 70]
    for i, y in enumerate(ys):
        g += arrow(64, 46, 112, y + 8, c['a'], True, 1.2)
        g += R(116, y, 76, 18, c['card'], c['line'], 1.2, r=5)
        g += T(154, y + 13, f'ROUTE {i+1}', 10, c['ink'], 600, 'middle')
        g += L(194, y + 9, 236, 46, c['a'], 1.2, cls='flow')
    g += R(238, 12, 160, 68, c['a'], c['a'], 1.4, r=7, op=.1)
    for i in range(3):
        g += R(250, 26 + i * 16, 54, 5, c['a'], r=2.5) + R(312, 26 + i * 16, 74 - i * 14, 5, c['mut'], r=2.5, op=.55)
    g += T(318, 94, 'SAME SCHEMA', 10, c['mut'], anchor='middle', ls=2)
    return g


def m_chess(c):
    pts = [(10, 36), (42, 32), (74, 38), (106, 30), (138, 34), (170, 28), (202, 30), (222, 76), (254, 74), (286, 80), (318, 78), (350, 84), (390, 82)]
    g = L(6, 46, 402, 46, c['line'], 1, '3 4')
    poly = ' '.join(f'{x},{y}' for x, y in pts)
    ln = polylen(pts) + 4
    g += (f'<polyline points="{poly}" fill="none" stroke="{c["a"]}" stroke-width="2.4" stroke-linejoin="round" '
          f'stroke-dasharray="{ln:.0f}" class="draw"/>')
    g += f'<circle cx="222" cy="76" r="6" fill="{c["r"]}" class="pulse"/>'
    g += T(232, 62, '?? WHY THIS MOVE', 10, c['r'], 700, ls=1)
    g += T(6, 92, 'MOVES →', 9, c['mut'], ls=2)
    return g, f'@keyframes draw{{from{{stroke-dashoffset:{ln:.0f}}}to{{stroke-dashoffset:0}}}}'


def m_voice(c):
    g = T(6, 12, 'AGENT', 10, c['a'], ls=2)
    for i in range(46):
        x = 6 + i * 8.6
        past = x > 232
        col = c['b'] if past else c['a']
        h = 10 + 56 * abs(math.sin(i * .9 + 1) * math.cos(i * .37))
        if past and i > 38:
            col = c['a']
            h *= .35
        g += R(x, 48 - h / 2, 4.5, h, col, r=2, op=.9, cls='bar', extra=f' style="animation-delay:{(i%9)*.12:.2f}s"')
    g += L(232, 4, 232, 92, c['r'], 1.6, '4 3')
    g += T(240, 12, 'USER INTERRUPTS', 10, c['r'], 700, ls=1)
    return g


def m_margin(c):
    g = ''
    for i in range(3):
        g += R(8 + i * 10, 10 + i * 8, 48, 62, c['card'], c['line'], 1.3, r=3)
    for i in range(4):
        g += R(36, 34 + i * 9, 24 - (i % 2) * 8, 3.5, c['mut'], r=2, op=.55)
    g += arrow(82, 46, 128, 46, c['a'])
    g += f'<circle cx="150" cy="46" r="12" fill="none" stroke="{c["a"]}" stroke-width="2"/>' + L(159, 55, 168, 64, c['a'], 2.4)
    g += T(152, 84, 'PAGES', 9, c['mut'], anchor='middle', ls=2)
    nodes = [(238, 24), (296, 14), (350, 36), (270, 62), (332, 78), (390, 56)]
    for a_, b_ in [(0, 1), (1, 2), (0, 3), (2, 4), (3, 4), (2, 5), (4, 5)]:
        hot = (a_, b_) in [(0, 3), (3, 4)]
        g += L(*nodes[a_], *nodes[b_], c['a'] if hot else c['line'], 1.8 if hot else 1.3, cls='flow' if hot else '')
    for i, (x, y) in enumerate(nodes):
        g += f'<circle cx="{x}" cy="{y}" r="6" fill="{c["card"]}" stroke="{c["a"] if i in (0,3,4) else c["mut"]}" stroke-width="1.6"/>'
    g += T(314, 94, 'EVIDENCE GRAPH', 9, c['mut'], anchor='middle', ls=2)
    return g


def m_paper(c):
    g = R(8, 6, 150, 82, c['card'], c['line'], 1.4, r=5) + T(18, 22, 'QUESTIONS', 9, c['b'], 700, ls=2)
    for i in range(4):
        g += T(18, 40 + i * 12, f'{i+1}.', 9, c['mut']) + R(32, 34 + i * 12, 100 - (i % 2) * 24, 4, c['mut'], r=2, op=.5)
    g += R(176, 6, 150, 82, c['card'], c['a'], 1.4, r=5) + T(186, 22, 'ANSWER KEY', 9, c['a'], 700, ls=2)
    for i in range(4):
        g += f'<path d="M188 {37+i*12} l3 3 l6 -7" fill="none" stroke="{c["a"]}" stroke-width="1.8" stroke-linecap="round"/>' + R(204, 34 + i * 12, 90 - (i % 2) * 20, 4, c['mut'], r=2, op=.5)
    g += f'<circle cx="368" cy="46" r="26" fill="none" stroke="{c["b"]}" stroke-width="1.8" stroke-dasharray="4 3" class="flow"/>'
    g += T(368, 50, 'DAILY', 11, c['b'], 700, 'middle', ls=1)
    return g


MINI = [
    ('004', 'key-sense', 'Why am I slow at typing, and did the practice actually fix it?', 'Next.js · Supabase', m_keys),
    ('005', 'form-lab', 'Which OCR approach extracts scanned forms best?', 'Python', m_form),
    ('006', 'chess-evaluator', 'Why did I play that move, not just that the evaluation dropped?', 'Python · Stockfish · TypeScript', m_chess),
    ('007', 'voice-agent', 'Can a support voice agent be interrupted naturally and still be trustworthy?', 'Pipecat · Gemini', m_voice),
    ('008', 'margin-pdf-voice-agent', 'Can you talk to a PDF and get answers grounded in its pages?', 'Pipecat · LangGraph · Neo4j', m_margin),
    ('009', 'paper-generator', 'Can practice tests be fresh every day from your own material?', 'Python', m_paper),
]


def mini(m, c):
    n, name, q, tags, fn = m
    W, H = 440, 262
    r = fn(c)
    extra_css = ''
    if isinstance(r, tuple):
        r, extra_css = r
    b = frame(W, H, c, 8)
    b += f'<g transform="translate(16,22)">{r}</g>'
    b += L(24, 126, W - 24, 126, c['line'], 1)
    b += T(24, 150, f'CASE {n}', 10.5, c['b'], ls=3)
    b += T(24, 174, name, 18, c['ink'], 700)
    y = 196
    for ln in wrap(q, W - 48, 12.5)[:2]:
        b += T(24, y, ln, 12.5, c['ink'])
        y += 17
    b += T(24, 242, tags, 11, c['a'], ls=.5)
    return svg(W, H, b, c, f'Case {n}: {name}', f'{q} Illustration of the approach.', extra_css)


# ------------------------------------------------------------------ INSTRUMENTS
def instruments(c):
    W = 900
    rows = [
        ('LANGUAGES', ['TypeScript', 'Python', 'Java', 'JavaScript', 'Shell', 'LaTeX'], False),
        ('WEB', ['Next.js', 'React', 'Vite', 'Tailwind CSS', 'shadcn/ui'], False),
        ('BACKEND', ['Node.js', 'Spring Boot', 'Flask', 'FastAPI'], False),
        ('DATA', ['PostgreSQL', 'Supabase', 'MongoDB', 'Neo4j'], False),
        ('AI', ['Gemini', 'CLIP + ONNX Runtime', 'LangGraph', 'Pipecat (realtime voice)'], True),
        ('DELIVERY', ['Docker', 'GitHub Actions', 'Vercel'], False),
    ]
    H = 82 + len(rows) * 38
    b = frame(W, H, c)
    b += T(48, 58, 'INSTRUMENTS', 12, c['b'], ls=3)
    b += T(W - 48, 58, 'FIG. 5  WHAT THE LAB RUNS ON', 11, c['mut'], anchor='end', ls=2)
    for i, (lab, items, hot) in enumerate(rows):
        y = 82 + i * 38
        b += T(48, y + 19, lab, 11, c['mut'], ls=2)
        x = 190
        for it in items:
            s, w = chip(x, y, it, 12.5, c, stroke=c['a'] if hot else c['line'], tcol=c['a'] if hot else c['ink'], h=28, padx=11)
            assert x + w < W - 40, f'row {lab} overflows'
            b += s
            x += w + 8
    return svg(W, H, b, c, 'Instruments', 'Languages, web, backend, data, AI and delivery tools I work with.')


def footer(c):
    W, H = 900, 84
    b = frame(W, H, c)
    b += T(48, 50, 'END OF FILE', 12, c['b'], ls=3)
    b += T(852, 50, '> next investigation', 13, c['a'], anchor='end')
    b += R(858, 38, 8, 15, c['a'], cls='blink')
    return svg(W, H, b, c, 'End of file', 'Next investigation loading.')


def main():
    os.makedirs(OUT, exist_ok=True)
    for old in glob.glob(os.path.join(OUT, '*.svg')):
        os.remove(old)
    made = []
    for mode, c in PAL.items():
        jobs = {'hero': hero(c), 'method': method(c), 'instruments': instruments(c), 'footer': footer(c)}
        for f in FEATURED:
            jobs[f'case-{f["name"]}'] = feature(f, c)
        for m in MINI:
            jobs[f'mini-{m[1]}'] = mini(m, c)
        for name, doc in jobs.items():
            minidom.parseString(doc)  # raises if not well-formed
            p = os.path.join(OUT, f'{name}-{mode}.svg')
            open(p, 'w', encoding='utf-8').write(doc)
            made.append(p)
    print(f'wrote {len(made)} svg files')


if __name__ == '__main__':
    main()
