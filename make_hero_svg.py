"""Generate a vector recreation of the hero illustration screenshot as SVG.

Coordinates follow the screenshot (1694x848) and are shifted by OFFSET so the
artwork starts near the origin.
"""
import math
import random
import sys

random.seed(7)
OX, OY = 150, 60
W, H = 1210, 680

out = []
defs = []


def P(x, y):
    return f"{x - OX:.1f},{y - OY:.1f}"


def X(x):
    return x - OX


def Y(y):
    return y - OY


def add(s):
    out.append(s)


# ---------------------------------------------------------------- palette
TEAL_BODY, TEAL_LINE, TEAL_DARK = "#9FD0CB", "#5FA8A1", "#4E9690"
CORAL_BODY, CORAL_LINE, CORAL_DARK = "#F29C9A", "#E0605E", "#C94B4A"
PINK_BODY, PINK_LINE, PINK_NUC = "#E7CFEA", "#B98BC0", "#C89ACB"
LILAC_BODY, LILAC_LINE, LILAC_NUC = "#D8D3F0", "#9C94CF", "#A9A2DC"
BLUE_BODY, BLUE_LINE, BLUE_NUC = "#C9DCF2", "#7E9FCB", "#8FB0DA"
CENTER_BODY, CENTER_LINE = "#EDE6F6", "#B9A6D9"
NET_NODE, NET_EDGE = "#3A7FC2", "#8DB6DE"
READ_COLORS = ["#8CC9A0", "#E88C8C", "#7FA6DB", "#EFC27A"]
SANKEY = {"blue": "#2E7DBF", "orange": "#EE8A2C", "green": "#3AA04A", "yellow": "#F2C230", "block": "#34A447"}


# ---------------------------------------------------------------- viruses
def virus(cx, cy, r, body, line, dark, spikes=None):
    spikes = spikes or max(12, int(r * 0.42))
    g = [f'<g class="virus">']
    for i in range(spikes):
        a = 2 * math.pi * i / spikes + random.uniform(-0.05, 0.05)
        x1, y1 = cx + r * math.cos(a), cy + r * math.sin(a)
        x2, y2 = cx + (r + r * 0.22) * math.cos(a), cy + (r + r * 0.22) * math.sin(a)
        g.append(f'<line x1="{X(x1):.1f}" y1="{Y(y1):.1f}" x2="{X(x2):.1f}" y2="{Y(y2):.1f}" stroke="{line}" stroke-width="{max(1.6, r*0.05):.1f}" stroke-linecap="round"/>')
        g.append(f'<circle cx="{X(x2):.1f}" cy="{Y(y2):.1f}" r="{max(2.2, r*0.075):.1f}" fill="{body}" stroke="{line}" stroke-width="1.2"/>')
    g.append(f'<circle cx="{X(cx)}" cy="{Y(cy)}" r="{r}" fill="{body}" stroke="{line}" stroke-width="{max(1.8, r*0.05):.1f}"/>')
    g.append(f'<circle cx="{X(cx - r*0.25):.1f}" cy="{Y(cy - r*0.3):.1f}" r="{r*0.55:.1f}" fill="#fff" opacity="0.18"/>')
    # surface proteins: small trefoils
    n = int(r * 0.28)
    placed = []
    tries = 0
    while len(placed) < n and tries < 500:
        tries += 1
        rr = r * math.sqrt(random.random()) * 0.78
        a = random.uniform(0, 2 * math.pi)
        px, py = cx + rr * math.cos(a), cy + rr * math.sin(a)
        if any((px - qx) ** 2 + (py - qy) ** 2 < (r * 0.22) ** 2 for qx, qy in placed):
            continue
        placed.append((px, py))
        s = r * 0.05
        rot = random.uniform(0, 120)
        g.append(f'<g transform="translate({X(px):.1f} {Y(py):.1f}) rotate({rot:.0f})" fill="{dark}" opacity="0.75">'
                 f'<circle cx="0" cy="{-s:.1f}" r="{s:.1f}"/><circle cx="{s*0.87:.1f}" cy="{s*0.5:.1f}" r="{s:.1f}"/>'
                 f'<circle cx="{-s*0.87:.1f}" cy="{s*0.5:.1f}" r="{s:.1f}"/></g>')
    g.append("</g>")
    add("\n".join(g))


add('<g id="viruses">')
virus(198, 100, 32, CORAL_BODY, CORAL_LINE, CORAL_DARK)
virus(405, 115, 34, TEAL_BODY, TEAL_LINE, TEAL_DARK)
virus(292, 186, 56, TEAL_BODY, TEAL_LINE, TEAL_DARK)
virus(203, 275, 33, TEAL_BODY, TEAL_LINE, TEAL_DARK)
add("</g>")

# arrow from virus to cell
add(f'<path d="M{P(333,250)} C{P(350,262)} {P(360,280)} {P(361,300)}" fill="none" stroke="#3B4A5A" stroke-width="2" stroke-linecap="round"/>')
add(f'<path d="M{P(355,293)} L{P(361,306)} L{P(366,292)}" fill="none" stroke="#3B4A5A" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>')


# ---------------------------------------------------------------- cells
def blob(cx, cy, r, wobble=0.04, n=10, seed=None):
    rnd = random.Random(seed)
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        rr = r * (1 + rnd.uniform(-wobble, wobble))
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    # Catmull-Rom -> cubic Bezier, closed
    d = f"M{P(*pts[0])}"
    for i in range(n):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f" C{P(*c1)} {P(*c2)} {P(*p2)}"
    return d + "Z"


def cell(cx, cy, r, body, line, nuc, nx, ny, nr, seed):
    add(f'<path d="{blob(cx, cy, r, seed=seed)}" fill="{body}" stroke="{line}" stroke-width="2"/>')
    add(f'<path d="{blob(cx - r*0.15, cy - r*0.2, r*0.6, seed=seed+1)}" fill="#fff" opacity="0.18"/>')
    add(f'<path d="{blob(nx, ny, nr, wobble=0.06, n=8, seed=seed+2)}" fill="{nuc}" stroke="{line}" stroke-width="1.6"/>')


add('<g id="cells">')
cell(290, 393, 68, PINK_BODY, PINK_LINE, PINK_NUC, 295, 393, 29, 1)
cell(428, 358, 72, LILAC_BODY, LILAC_LINE, LILAC_NUC, 443, 375, 29, 2)
cell(235, 503, 66, PINK_BODY, PINK_LINE, PINK_NUC, 244, 508, 29, 3)
cell(292, 610, 66, LILAC_BODY, LILAC_LINE, LILAC_NUC, 290, 603, 30, 4)
cell(416, 640, 68, BLUE_BODY, BLUE_LINE, BLUE_NUC, 421, 651, 30, 5)
add("</g>")

# docking coral virus (drawn over the lilac cell)
add('<g id="docking-virus">')
virus(448, 245, 56, CORAL_BODY, CORAL_LINE, CORAL_DARK)
add("</g>")

# central cell with dashed (porous) membrane
add('<g id="center-cell">')
ccx, ccy, ccr = 383, 500, 88
add(f'<circle cx="{X(ccx)}" cy="{Y(ccy)}" r="{ccr}" fill="{CENTER_BODY}"/>')
add(f'<circle cx="{X(ccx)}" cy="{Y(ccy)}" r="{ccr}" fill="none" stroke="{CENTER_LINE}" stroke-width="5" stroke-dasharray="70 9" stroke-linecap="round"/>')
add(f'<circle cx="{X(ccx)}" cy="{Y(ccy)}" r="{ccr-6}" fill="none" stroke="{CENTER_LINE}" stroke-width="1" opacity="0.5"/>')

# DNA double helix, diagonal
x0, y0, x1, y1 = 318, 510, 418, 446
L = math.hypot(x1 - x0, y1 - y0)
ux, uy = (x1 - x0) / L, (y1 - y0) / L
vx, vy = -uy, ux
amp, turns = 9, 3.2
s1, s2, rungs = [], [], []
for i in range(121):
    t = i / 120
    ph = 2 * math.pi * turns * t
    bx, by = x0 + ux * L * t, y0 + uy * L * t
    s1.append((bx + vx * amp * math.sin(ph), by + vy * amp * math.sin(ph)))
    s2.append((bx - vx * amp * math.sin(ph), by - vy * amp * math.sin(ph)))
    if i % 4 == 2:
        rungs.append((s1[-1], s2[-1], READ_COLORS[(i // 4) % 4]))
for a, b, c in rungs:
    add(f'<line x1="{X(a[0]):.1f}" y1="{Y(a[1]):.1f}" x2="{X(b[0]):.1f}" y2="{Y(b[1]):.1f}" stroke="{c}" stroke-width="1.6"/>')
add(f'<polyline points="{" ".join(P(*p) for p in s1)}" fill="none" stroke="#3E6FB0" stroke-width="2.4" stroke-linecap="round"/>')
add(f'<polyline points="{" ".join(P(*p) for p in s2)}" fill="none" stroke="#7A5CB8" stroke-width="2.4" stroke-linecap="round"/>')


# mRNA squiggles: start inside the nucleus area and leave the cell to the right
def squiggle(xa, ya, xb, yb, amp=4, waves=5, width=1.6, color="#5C6F8E"):
    pts = []
    for i in range(81):
        t = i / 80
        x = xa + (xb - xa) * t
        y = ya + (yb - ya) * t + amp * math.sin(2 * math.pi * waves * t)
        pts.append(P(x, y))
    return f'<polyline points="{" ".join(pts)}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" opacity="0.85"/>'


for (xa, ya, xb, yb, w) in [(350, 488, 445, 478, 6), (360, 520, 452, 512, 6), (350, 550, 440, 545, 6), (395, 500, 460, 498, 4)]:
    add(squiggle(xa, ya, xb, yb, waves=w))
add("</g>")

# transcripts leaving the cell
add('<g id="transcripts">')
for i, (ya, yb) in enumerate([(492, 497), (510, 515), (530, 540), (552, 562), (570, 585)]):
    add(squiggle(462, ya, 545, yb, amp=3, waves=4.5, width=1.4, color="#6E7FA0"))
add("</g>")

# ---------------------------------------------------------------- sequencing reads ribbons
add('<g id="reads">')
bands = [("#DCEFE2", 488), ("#DDE6F7", 518), ("#FBE7CF", 548), ("#F9DCDC", 578)]


def ribbon_y(x, base):
    t = (x - 520) / (905 - 520)
    return base - 12 * math.sin(math.pi * t * 1.1) + 18 * t


for color, base in bands:
    top, bot = [], []
    for i in range(61):
        x = 520 + (895 - 520) * i / 60
        yc = ribbon_y(x, base)
        top.append((x, yc - 11))
        bot.append((x, yc + 11))
    xe = 908
    ye = ribbon_y(895, base)
    d = "M" + " L".join(P(*p) for p in top) + f" L{P(895, ye-14)} L{P(xe, ye)} L{P(895, ye+14)} L" + " L".join(P(*p) for p in reversed(bot)) + "Z"
    add(f'<path d="{d}" fill="{color}" opacity="0.95"/>')

# read fragments as small rounded rectangles following the ribbons
for bi, (_, base) in enumerate(bands):
    for row in (-6, 6):
        x = 565 + random.uniform(0, 20) + (18 if row > 0 else 0)
        while x < 880:
            w = random.uniform(20, 28)
            yc = ribbon_y(x + w / 2, base) + row
            ang = math.degrees(math.atan2(ribbon_y(x + w, base) - ribbon_y(x, base), w))
            c = random.choice(READ_COLORS)
            add(f'<rect x="{X(x):.1f}" y="{Y(yc)-3.5:.1f}" width="{w:.1f}" height="7" rx="2" fill="{c}" stroke="#fff" stroke-width="0.6" '
                f'transform="rotate({ang:.1f} {X(x + w/2):.1f} {Y(yc):.1f})"/>')
            x += w + random.uniform(12, 40)
add("</g>")

# ---------------------------------------------------------------- network
add('<g id="network">')
ncx, ncy, nR = 1025, 245, 98
nodes = []
ring = 34
for i in range(ring):
    a = 2 * math.pi * i / ring + random.uniform(-0.04, 0.04)
    rr = nR * random.uniform(0.95, 1.03)
    nodes.append((ncx + rr * math.cos(a), ncy + rr * math.sin(a), random.choice([2.2, 2.6, 3, 3.5, 4, 5, 7, 9])))
for _ in range(14):
    a = random.uniform(0, 2 * math.pi)
    rr = nR * math.sqrt(random.uniform(0.05, 0.6))
    nodes.append((ncx + rr * math.cos(a), ncy + rr * math.sin(a), random.choice([4, 5, 6, 8, 10, 11])))
edges = set()
for i in range(len(nodes)):
    k = 1 if nodes[i][2] < 6 else 4
    for _ in range(k):
        j = random.randrange(len(nodes))
        if j != i:
            edges.add((min(i, j), max(i, j)))
for i, j in edges:
    a, b = nodes[i], nodes[j]
    add(f'<line x1="{X(a[0]):.1f}" y1="{Y(a[1]):.1f}" x2="{X(b[0]):.1f}" y2="{Y(b[1]):.1f}" stroke="{NET_EDGE}" stroke-width="0.7" opacity="0.7"/>')
for x, y, r in nodes:
    add(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="{r}" fill="{NET_NODE}"/>')
add("</g>")

# ---------------------------------------------------------------- UMAP panel
add('<g id="umap">')
add(f'<rect x="{X(1168)}" y="{Y(167)}" width="158" height="163" rx="4" fill="#fff" stroke="#B7C0CC" stroke-width="1.2"/>')


def cluster(cx, cy, sx, sy, rot, n, color):
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    pts = []
    for _ in range(n):
        u, v = random.gauss(0, sx), random.gauss(0, sy)
        if (u / sx) ** 2 + (v / sy) ** 2 > 5:
            continue
        pts.append(f'<circle cx="{X(cx + u*c - v*s):.1f}" cy="{Y(cy + u*s + v*c):.1f}" r="1.1"/>')
    add(f'<g fill="{color}" opacity="0.75">' + "".join(pts) + "</g>")


cluster(1272, 200, 7, 10, 20, 320, "#6EC1C0")
cluster(1262, 220, 4, 3, 0, 60, "#6EC1C0")
cluster(1208, 255, 8, 12, 15, 380, "#B49BE3")
cluster(1282, 284, 15, 7, -55, 380, "#E2AA45")
add("</g>")

# ---------------------------------------------------------------- tripartite / sankey-like flow
add('<g id="flow">')
grad_id = 0


def grad(c1, c2):
    global grad_id
    grad_id += 1
    gid = f"g{grad_id}"
    defs.append(f'<linearGradient id="{gid}" x1="0" x2="1" y1="0" y2="0"><stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient>')
    return gid


def band(xa, ya0, ya1, xb, yb0, yb1, fill, opacity=0.85):
    mx = (xa + xb) / 2
    d = (f"M{P(xa, ya0)} C{P(mx, ya0)} {P(mx, yb0)} {P(xb, yb0)} L{P(xb, yb1)} "
         f"C{P(mx, yb1)} {P(mx, ya1)} {P(xa, ya1)}Z")
    add(f'<path d="{d}" fill="{fill}" opacity="{opacity}"/>')


groups = [("blue", 480, 545, 8), ("orange", 556, 652, 13), ("green", 662, 703, 6)]
BAR1, BAR2 = 1000, 1215
# leaf nodes fanning into first bar
for name, y0, y1, n in groups:
    col = SANKEY[name]
    ys = [y0 + (y1 - y0) * i / (n - 1) for i in range(n)]
    for y in ys:
        for _ in range(3):
            yt = random.uniform(y0, y1)
            add(f'<path d="M{P(943, y)} C{P(970, y)} {P(975, yt)} {P(BAR1, yt)}" fill="none" stroke="{col}" stroke-width="1" opacity="0.7"/>')
    for y in ys:
        add(f'<circle cx="{X(943)}" cy="{Y(y):.1f}" r="3.2" fill="{col}"/>')
    add(f'<rect x="{X(BAR1)-3}" y="{Y(y0)}" width="7" height="{y1-y0}" rx="2" fill="{col}"/>')

# flows between bar1 and bar2 (crossing)
band(BAR1 + 4, 482, 528, BAR2 - 20, 600, 650, f"url(#{grad('#2E7DBF', '#F2C230')})", 0.7)
band(BAR1 + 4, 528, 545, BAR2 - 20, 480, 500, f"url(#{grad('#2E7DBF', '#F2C230')})", 0.55)
band(BAR1 + 4, 558, 610, BAR2 - 20, 500, 560, f"url(#{grad('#EE8A2C', '#F2C230')})", 0.7)
band(BAR1 + 4, 610, 652, BAR2 - 20, 650, 690, f"url(#{grad('#EE8A2C', '#F2C230')})", 0.6)
band(BAR1 + 4, 662, 703, BAR2 - 20, 560, 600, f"url(#{grad('#3AA04A', '#F2C230')})", 0.7)
# fine strands into the second bar
for _ in range(40):
    ya = random.uniform(486, 698)
    yb = random.uniform(482, 700)
    add(f'<path d="M{P(BAR2-60, ya)} C{P(BAR2-35, ya)} {P(BAR2-30, yb)} {P(BAR2, yb)}" fill="none" stroke="#E7B92A" stroke-width="0.9" opacity="0.6"/>')
add(f'<rect x="{X(BAR2)-4}" y="{Y(474)}" width="9" height="234" rx="3" fill="{SANKEY["yellow"]}"/>')

# topic blocks on the right
for y0 in (482, 516, 632, 667):
    add(f'<rect x="{X(1203)}" y="{Y(y0)}" width="127" height="28" fill="{SANKEY["block"]}"/>')
add("</g>")

svg = [
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t">',
    '<title id="t">From viral infection to single-cell sequencing, networks, UMAP and topic models</title>',
    "<defs>" + "".join(defs) + "</defs>",
    *out,
    "</svg>",
]
open(sys.argv[1], "w").write("\n".join(svg))
