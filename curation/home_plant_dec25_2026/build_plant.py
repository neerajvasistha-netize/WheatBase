#!/usr/bin/env python3
"""Builds the wheat plant illustration shown on the WheatBase Home page (original artwork, drawn in code).
Output: plant_scene.svg (the <svg> element, inserted between the plant markers of web/index.html).
Every interactive element carries class "part" and data-part = spike | grain | leaf | stem | root | time | stress | plant."""
import math, random, sys
R = random.Random(11)
PREC = 1
def f(x):
    if PREC == 0: return str(int(round(x)))
    s = f"{x:.1f}"
    return s[:-2] if s.endswith(".0") else s
def pt(p): return f"{f(p[0])} {f(p[1])}"

def bez(p, t):
    u = 1 - t
    return (u**3*p[0][0] + 3*u*u*t*p[1][0] + 3*u*t*t*p[2][0] + t**3*p[3][0],
            u**3*p[0][1] + 3*u*u*t*p[1][1] + 3*u*t*t*p[2][1] + t**3*p[3][1])
def bezd(p, t):
    u = 1 - t
    return (3*u*u*(p[1][0]-p[0][0]) + 6*u*t*(p[2][0]-p[1][0]) + 3*t*t*(p[3][0]-p[2][0]),
            3*u*u*(p[1][1]-p[0][1]) + 6*u*t*(p[2][1]-p[1][1]) + 3*t*t*(p[3][1]-p[2][1]))

def leaf(P, W, n=30, base_w=0.32, peak=0.28):
    """leaf blade: polygon around the bezier centre line, wide at the 28 % point, pointed tip"""
    C, L, Rr = [], [], []
    for i in range(n + 1):
        t = i / n
        c = bez(P, t); d = bezd(P, t); m = math.hypot(*d) or 1
        nx, ny = -d[1]/m, d[0]/m
        if t < peak: w = W*(base_w + (1-base_w)*math.sin(t/peak*math.pi/2))
        else: w = W*(max(0.0, (1-t)/(1-peak))**0.82)
        C.append(c); L.append((c[0]+nx*w/2, c[1]+ny*w/2)); Rr.append((c[0]-nx*w/2, c[1]-ny*w/2))
    outline = "M" + " L".join(pt(p) for p in L + Rr[::-1]) + "Z"
    half = "M" + " L".join(pt(p) for p in C + L[::-1]) + "Z"
    mid = "M" + " L".join(pt(p) for p in C[1:-1])
    veins = ""
    for k in (-0.32, 0.32):
        v = []
        for i in range(3, n - 2):
            c = C[i]; l = L[i]; r = Rr[i]
            q = l if k > 0 else r
            v.append((c[0] + (q[0]-c[0])*abs(k)*2, c[1] + (q[1]-c[1])*abs(k)*2))
        veins += "M" + " L".join(pt(p) for p in v)
    return outline, half, mid, veins

def smooth(pts):
    if len(pts) < 3: return "M" + " L".join(pt(p) for p in pts)
    d = f"M{pt(pts[0])} L{pt(((pts[0][0]+pts[1][0])/2, (pts[0][1]+pts[1][1])/2))}"
    for i in range(1, len(pts)-1):
        m = ((pts[i][0]+pts[i+1][0])/2, (pts[i][1]+pts[i+1][1])/2)
        d += f" Q{pt(pts[i])} {pt(m)}"
    return d + f" L{pt(pts[-1])}"

def stem_path(P): return f"M{pt(P[0])} C{pt(P[1])} {pt(P[2])} {pt(P[3])}"

def seg(P, t0, t1, k=8):
    pts = [bez(P, t0 + (t1-t0)*i/k) for i in range(k + 1)]
    return "M" + " L".join(pt(p) for p in pts)

out = []
A = out.append
A('<svg class="plantsvg" id="plantSvg" viewBox="0 0 900 600" role="group" aria-label="Wheat plant: hover a part to see the loci mapped to it" preserveAspectRatio="xMidYMid meet">')
# ---------------------------------------------------------------- defs
A('<defs>')
A('<linearGradient id="pSky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#bfe0ee"/><stop offset=".55" stop-color="#e9f1dc"/><stop offset="1" stop-color="#f6ecc4"/></linearGradient>')
A('<radialGradient id="pGlow" cx=".28" cy=".16" r=".55"><stop offset="0" stop-color="#fff6c8" stop-opacity=".9"/><stop offset="1" stop-color="#fff6c8" stop-opacity="0"/></radialGradient>')
A('<linearGradient id="pSoil" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8d6a45"/><stop offset=".5" stop-color="#6b4a30"/><stop offset="1" stop-color="#4b3322"/></linearGradient>')
A('<linearGradient id="pHill1" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e9d58b"/><stop offset="1" stop-color="#cdb665"/></linearGradient>')
A('<linearGradient id="pHill2" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#dcc274"/><stop offset="1" stop-color="#b79d4c"/></linearGradient>')
A('<linearGradient id="pLeaf" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#b3d97a"/><stop offset=".5" stop-color="#78b24d"/><stop offset="1" stop-color="#3f8a3a"/></linearGradient>')
A('<linearGradient id="pSheath" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#9ccb68"/><stop offset=".55" stop-color="#6aa646"/><stop offset="1" stop-color="#4c8a3a"/></linearGradient>')
A('<linearGradient id="pStem" gradientUnits="userSpaceOnUse" x1="0" y1="440" x2="0" y2="200"><stop offset="0" stop-color="#4f8c3b"/><stop offset=".6" stop-color="#8fb048"/><stop offset="1" stop-color="#d1b552"/></linearGradient>')
A('<linearGradient id="pSpk" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f6e08f"/><stop offset=".55" stop-color="#e5b94d"/><stop offset="1" stop-color="#c58f2a"/></linearGradient>')
A('<radialGradient id="pGrainBg" cx=".5" cy=".42" r=".6"><stop offset="0" stop-color="#fffdf3"/><stop offset="1" stop-color="#f3e6bd"/></radialGradient>')
A('<linearGradient id="pBran" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#d9a054"/><stop offset="1" stop-color="#a86a2c"/></linearGradient>')
A('<radialGradient id="pSun" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#fff3a6"/><stop offset=".7" stop-color="#ffd24d"/><stop offset="1" stop-color="#f6ae2d"/></radialGradient>')
A('<linearGradient id="pCloud" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#cfdbe6"/></linearGradient>')
# one wheat spike in local coordinates: base at (0,0), tip towards -y
sp = []
N = 14; Lax = 128.0
def axis(t): return (9*math.sin(t*math.pi*0.85)*t, -Lax*t)
sp.append('<g id="spk">')
rach = [axis(i/20) for i in range(21)]
sp.append(f'<path d="M{" L".join(pt(p) for p in rach)}" fill="none" stroke="#bf9a39" stroke-width="3.4" stroke-linecap="round"/>')
items = []
for i in range(N, -1, -1):          # tip first, base last (lower spikelets overlap)
    t = 0.07 + 0.90*i/N
    ax = axis(t); eps = 0.01
    a2 = axis(min(1, t+eps)); a1 = axis(t-eps)
    dx, dy = a2[0]-a1[0], a2[1]-a1[1]; m = math.hypot(dx, dy)
    nx, ny = -dy/m, dx/m                 # normal
    side = 1 if i % 2 == 0 else -1
    term = (i == N)
    if term: side = 0
    sc = 1 - 0.26*t
    Ls = 37*sc; w = 8.4*sc
    px, py = ax[0] + side*nx*6.4, ax[1] + side*ny*6.4
    ang = side*25
    g = [f'<g transform="translate({f(px)} {f(py)}) rotate({f(ang)})">']
    # awns first
    LA = 36 + 34*t
    for k, da in ((-1, -17), (0, 0), (1, 17)):
        if term and k != 0 and False: continue
        a = math.radians(da + side*4)
        ex, ey = math.sin(a)*LA, -Ls - math.cos(a)*LA
        cx, cy = math.sin(a)*LA*0.35 + side*1.5, -Ls - math.cos(a)*LA*0.55
        g.append(f'<path d="M0 {f(-Ls+3)} Q{f(cx)} {f(cy)} {f(ex)} {f(ey)}" fill="none" stroke="#d9b552" stroke-width="{0.9 if k else 1.1}" stroke-linecap="round"/>')
    g.append(f'<path d="M0 0 C{f(-w*1.0)} {f(-Ls*0.12)} {f(-w*0.95)} {f(-Ls*0.72)} 0 {f(-Ls)} C{f(w*0.95)} {f(-Ls*0.72)} {f(w*1.0)} {f(-Ls*0.12)} 0 0Z" fill="url(#pSpk)" stroke="#a9781f" stroke-width=".7"/>')
    g.append(f'<path d="M0 -1.5 C1 {f(-Ls*0.4)} 1 {f(-Ls*0.72)} 0 {f(-Ls+2)}" fill="none" stroke="#a9781f" stroke-width=".6" opacity=".7"/>')
    g.append(f'<path d="M{f(-w*0.75)} {f(-Ls*0.38)} Q0 {f(-Ls*0.52)} {f(w*0.75)} {f(-Ls*0.38)} M{f(-w*0.6)} {f(-Ls*0.58)} Q0 {f(-Ls*0.7)} {f(w*0.6)} {f(-Ls*0.58)}" fill="none" stroke="#fff3c0" stroke-width=".8" opacity=".75"/>')
    g.append('</g>')
    sp.append("".join(g))
sp.append('</g>')
A("".join(sp))
A('</defs>')
# ---------------------------------------------------------------- scene
A('<rect width="900" height="600" fill="url(#pSky)"/><rect width="900" height="440" fill="url(#pGlow)"/>')
# distant field
A('<path d="M0 392 C120 366 240 376 360 384 C500 394 640 360 780 372 C840 377 880 384 900 386 L900 450 L0 450Z" fill="url(#pHill2)" opacity=".85"/>')
A('<path d="M0 410 C140 388 270 402 400 410 C540 418 700 392 900 404 L900 450 L0 450Z" fill="url(#pHill1)"/>')
tiny = []
for k in range(58):
    x = R.uniform(8, 892); y = R.uniform(404, 436); s = R.uniform(0.13, 0.2)
    tiny.append(f'<use href="#spk" transform="translate({f(x)} {f(y)}) scale({f(s)}) rotate({f(R.uniform(-5,5))})" opacity="{f(R.uniform(.55,.9))}"/>')
A('<g aria-hidden="true">' + "".join(tiny) + '</g>')
# soil
A('<rect y="440" width="900" height="160" fill="url(#pSoil)"/>')
A('<path d="M0 440 C60 432 110 446 170 438 C240 430 300 446 370 440 C440 434 500 446 570 438 C650 430 720 446 790 438 C840 432 880 440 900 438 L900 452 L0 452Z" fill="#7a5a38" opacity=".9"/>')
sk = []
cols = ["#a98660", "#5b4029", "#8a6a47", "#3e2b1b", "#b89a73", "#6e5034"]
for k in range(210):
    x = R.uniform(0, 900); y = R.uniform(452, 598); r = R.uniform(0.8, 2.6)
    sk.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="{R.choice(cols)}" opacity="{f(R.uniform(.35,.8))}"/>')
for (x, y, rx, ry) in ((120, 540, 17, 10), (770, 560, 20, 11), (700, 500, 12, 7), (240, 580, 11, 6), (850, 480, 10, 6)):
    sk.append(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="#9b8a76" opacity=".85"/><ellipse cx="{x-3}" cy="{y-2}" rx="{rx*0.55:.1f}" ry="{ry*0.45:.1f}" fill="#c3b49d" opacity=".5"/>')
A('<g aria-hidden="true">' + "".join(sk) + '</g>')

# ---------------------------------------------------------------- roots (interactive: root)
CX, CY = 450.0, 441.0
PREC = 0
pri, sec, ter = [], [], []
nroots = 17
for k in range(nroots):
    th = -78 + 156*k/(nroots-1) + R.uniform(-5, 5)        # degrees from straight down
    L = R.uniform(125, 175) * (1 - 0.3*abs(th)/80)
    x, y = CX + R.uniform(-5, 5), CY + 3
    ang = math.radians(th)
    pts = [(x, y)]
    steps = 22
    for s in range(steps):
        ang += math.radians(R.uniform(-5, 5)) + (0 - ang)*0.045   # drift back towards vertical
        x += math.sin(ang)*L/steps; y += math.cos(ang)*L/steps
        if y > 592: y = 592
        pts.append((x, y))
        if s > 3 and s % 3 == 0 and y < 570:
            for sd in (-1, 1):
                if R.random() < 0.72:
                    a2 = ang + sd*math.radians(R.uniform(48, 80))
                    Ls = R.uniform(16, 44) * (1 - s/steps*0.5)
                    sx, sy = x, y; sp_ = [(sx, sy)]
                    for q in range(6):
                        a2 += math.radians(R.uniform(-3, 3))
                        sx += math.sin(a2)*Ls/6; sy += math.cos(a2)*Ls/6 + 0.9
                        sp_.append((sx, sy))
                        if q in (2, 4) and R.random() < 0.7 and sy < 585:
                            a3 = a2 + R.choice((-1, 1))*math.radians(R.uniform(40, 75))
                            ter_pts = [(sx, sy), (sx + math.sin(a3)*R.uniform(6, 13), sy + math.cos(a3)*R.uniform(6, 13))]
                            ter.append("M" + " L".join(pt(p) for p in ter_pts))
                    sec.append(smooth(sp_))
    pri.append(smooth(pts))
rootg = ['<g class="part" data-part="root">']
rootg.append('<rect x="130" y="436" width="640" height="160" fill="transparent"/>')   # hit area over the root zone
for d, w, c in ((pri, 4.2, "#b99d63"), (sec, 2.4, "#b99d63"), (ter, 1.5, "#b99d63"), (pri, 2.7, "#f6ead0"), (sec, 1.3, "#f1e2bf"), (ter, 0.8, "#ecdcb4")):
    rootg.append(f'<path d="{"".join(d)}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')
PREC = 1
# crown
rootg.append(f'<ellipse cx="{CX}" cy="{CY-3}" rx="17" ry="9" fill="#d9c58a" stroke="#a88a4a" stroke-width="1.2"/><path d="M{CX-13} {CY-6} q13 -8 26 0" stroke="#fff4cf" stroke-width="1.4" fill="none" opacity=".7"/>')
rootg.append('</g>')
A("".join(rootg))

# ---------------------------------------------------------------- plant geometry
main_stem = [(450, 441), (446, 372), (457, 304), (452, 222)]
lt_stem = [(443, 441), (420, 392), (348, 372), (343, 300)]
rt_stem = [(457, 441), (482, 394), (556, 374), (560, 304)]
def leaf_group(P, W, sheath=None, lighter=False):
    o, h, m, v = leaf(P, W)
    s = ""
    if sheath:
        s = f'<path d="{sheath}" fill="none" stroke="url(#pSheath)" stroke-width="10.5" stroke-linecap="round"/><path d="{sheath}" fill="none" stroke="#e6f3c8" stroke-width="2" stroke-linecap="round" opacity=".35" transform="translate(-2.2 0)"/>'
    return (f'{s}<path d="{o}" fill="url(#pLeaf)" stroke="#3a7a32" stroke-width=".9" stroke-linejoin="round"/>'
            f'<path d="{h}" fill="#fff" opacity=".16"/><path d="{m}" fill="none" stroke="#2f6e2c" stroke-width="1.2" opacity=".55"/>'
            f'<path d="{v}" fill="none" stroke="#2f6e2c" stroke-width=".6" opacity=".28"/>')

# --- stems and tillers (part: stem)
stg = ['<g class="part" data-part="stem">']
def stem_hit(P, w=22): return f'<path d="{stem_path(P)}" fill="none" stroke="transparent" stroke-width="{w}"/>'
for P, w in ((lt_stem, 6), (rt_stem, 6)):
    stg.append(f'<path d="{stem_path(P)}" fill="none" stroke="#6b9a42" stroke-width="{w+2.2}" stroke-linecap="round" opacity=".5"/>')
    stg.append(f'<path d="{stem_path(P)}" fill="none" stroke="url(#pStem)" stroke-width="{w}" stroke-linecap="round"/>')
    stg.append(stem_hit(P, 20))
stg.append('</g>')
A("".join(stg))
# tiller leaves + basal leaves (part: leaf)
lg = ['<g class="part" data-part="leaf">']
lg.append(leaf_group([(346, 352), (318, 312), (278, 318), (252, 358)], 15))
lg.append(leaf_group([(558, 354), (590, 314), (632, 320), (660, 362)], 15))
lg.append(leaf_group([(443, 436), (428, 408), (408, 372), (388, 326)], 14))        # young basal leaf
lg.append(leaf_group([(458, 436), (476, 408), (498, 372), (520, 326)], 14))
lg.append('</g>')
A("".join(lg))

# --- main culm
mg = ['<g class="part" data-part="stem">']
mg.append(f'<path d="{stem_path(main_stem)}" fill="none" stroke="#6b9a42" stroke-width="12" stroke-linecap="round" opacity=".45"/>')
mg.append(f'<path d="{stem_path(main_stem)}" fill="none" stroke="url(#pStem)" stroke-width="9" stroke-linecap="round"/>')
mg.append(f'<path d="{stem_path(main_stem)}" fill="none" stroke="#f3f7d6" stroke-width="1.6" stroke-linecap="round" opacity=".35" transform="translate(-2.2 0)"/>')
mg.append(stem_hit(main_stem, 24))
for t in (0.30, 0.55, 0.78):
    p = bez(main_stem, t)
    mg.append(f'<ellipse cx="{f(p[0])}" cy="{f(p[1])}" rx="7.2" ry="3.4" fill="#4f7d34" stroke="#3d6a2a" stroke-width=".8"/>')
mg.append('</g>')
# main leaves on top of the stem (part: leaf)
def sheath_between(t0, t1): return seg(main_stem, t0, t1, 10)
ml = ['<g class="part" data-part="leaf">']
ml.append(leaf_group([bez(main_stem, 0.62), (402, 282), (286, 284), (196, 374)], 25, sheath_between(0.30, 0.62)))      # leaf 1 (left, low)
ml.append(leaf_group([bez(main_stem, 0.80), (528, 228), (640, 224), (716, 316)], 25, sheath_between(0.55, 0.80)))     # leaf 2 (right)
ml.append(leaf_group([bez(main_stem, 0.93), (414, 180), (330, 160), (262, 212)], 23, sheath_between(0.78, 0.93)))     # flag leaf (left, high)
ml.append('</g>')
A("".join(mg))
A("".join(ml))
# tiller spikes (part: spike)
A('<g class="part" data-part="spike"><use href="#spk" transform="translate(343 300) rotate(-4) scale(.84)"/><use href="#spk" transform="translate(560 304) rotate(5) scale(.80)"/><ellipse cx="342" cy="232" rx="52" ry="96" fill="transparent"/><ellipse cx="562" cy="238" rx="52" ry="94" fill="transparent"/></g>')
# main spike (part: spike)
A('<g class="part" data-part="spike"><use href="#spk" transform="translate(452 222) rotate(2) scale(.9)"/><ellipse cx="456" cy="122" rx="70" ry="118" fill="transparent"/></g>')

# ---------------------------------------------------------------- grain inset (part: grain)
gx, gy = 802, 300
gr = [f'<g class="part" data-part="grain">']
gr.append(f'<circle cx="{gx}" cy="{gy}" r="66" fill="url(#pGrainBg)" stroke="#cfae5a" stroke-width="3"/>')
gr.append(f'<circle cx="{gx}" cy="{gy}" r="60" fill="none" stroke="#e8d79a" stroke-width="1"/>')
gr.append(f'<g transform="translate({gx} {gy}) rotate(24) scale(1.28) translate({-gx} {-gy})">')
gr.append(f'<path d="M{gx} {gy-47} C{gx+33} {gy-42} {gx+37} {gy+22} {gx+12} {gy+47} C{gx+6} {gy+52} {gx-6} {gy+52} {gx-12} {gy+47} C{gx-37} {gy+22} {gx-33} {gy-42} {gx} {gy-47}Z" fill="url(#pBran)" stroke="#8a5420" stroke-width="1.6"/>')
gr.append(f'<path d="M{gx} {gy-39} C{gx+26} {gy-35} {gx+29} {gy+16} {gx+9} {gy+38} C{gx+4} {gy+42} {gx-4} {gy+42} {gx-9} {gy+38} C{gx-29} {gy+16} {gx-26} {gy-35} {gx} {gy-39}Z" fill="#f9efd0" stroke="#e1c27a" stroke-width="2"/>')
gr.append(f'<path d="M{gx-18} {gy-6} C{gx-22} {gy+20} {gx-10} {gy+34} {gx-2} {gy+40} C{gx+4} {gy+30} {gx+4} {gy+10} {gx-3} {gy-4} C{gx-8} {gy-12} {gx-14} {gy-12} {gx-18} {gy-6}Z" fill="#ecb844" stroke="#b9801f" stroke-width="1.2"/>')
gr.append(f'<path d="M{gx-12} {gy+4} q6 -8 10 2 M{gx-12} {gy+14} q6 -8 10 2" fill="none" stroke="#fff0b0" stroke-width="1" opacity=".8"/>')
gr.append(f'<path d="M{gx+4} {gy-40} C{gx+12} {gy-10} {gx+12} {gy+20} {gx+6} {gy+40}" fill="none" stroke="#9b6a35" stroke-width="1.3" opacity=".7"/>')
gr.append("".join(f'<path d="M{gx+i*3.2:.1f} {gy-46} l{i*1.3:.1f} -7" stroke="#e8c880" stroke-width=".9"/>' for i in range(-4, 5)))
gr.append('</g></g>')
A("".join(gr))
# leader from the grain to the spike
A(f'<path d="M{gx-66} {gy-22} C{gx-130} {gy-70} 560 150 506 124" fill="none" stroke="#9c8a4a" stroke-width="1.4" stroke-dasharray="2 5" stroke-linecap="round" aria-hidden="true"/>')

# ---------------------------------------------------------------- sun (time) and cloud (stress)
sx, sy = 178, 86
su = [f'<g class="part" data-part="time">']
su.append(f'<circle cx="{sx}" cy="{sy}" r="46" fill="transparent"/>')
rays = []
for k in range(14):
    a = math.radians(k*360/14)
    r1, r2 = 40, 52 if k % 2 == 0 else 47
    rays.append(f'M{f(sx+math.cos(a)*r1)} {f(sy+math.sin(a)*r1)} L{f(sx+math.cos(a)*r2)} {f(sy+math.sin(a)*r2)}')
su.append(f'<path d="{"".join(rays)}" stroke="#f0a92c" stroke-width="3.2" stroke-linecap="round"/>')
su.append(f'<circle cx="{sx}" cy="{sy}" r="31" fill="url(#pSun)" stroke="#e8a21f" stroke-width="1.5"/>')
su.append(f'<path d="M{sx-14} {sy-12} q8 -9 20 -5" stroke="#fffbe0" stroke-width="3" fill="none" stroke-linecap="round" opacity=".8"/>')
su.append('</g>')
A("".join(su))
cx0, cy0 = 735, 92
cl = ['<g class="part" data-part="stress">']
cl.append(f'<rect x="{cx0-70}" y="{cy0-42}" width="170" height="108" fill="transparent"/>')
cloud = f'M{cx0-52} {cy0+16} C{cx0-72} {cy0+16} {cx0-74} {cy0-14} {cx0-50} {cy0-16} C{cx0-48} {cy0-40} {cx0-14} {cy0-46} {cx0-4} {cy0-26} C{cx0+8} {cy0-48} {cx0+46} {cy0-40} {cx0+44} {cy0-14} C{cx0+68} {cy0-16} {cx0+70} {cy0+16} {cx0+46} {cy0+16}Z'
cl.append(f'<path d="{cloud}" fill="url(#pCloud)" stroke="#aebfce" stroke-width="1.4"/>')
for dx_, dy_ in ((-34, 34), (-14, 44), (8, 33), (28, 44), (-24, 56), (18, 58)):
    cl.append(f'<path d="M{cx0+dx_} {cy0+dy_-9} q-5 8 0 12 q5 -4 0 -12Z" fill="#5aa8e6" stroke="#2f7fc4" stroke-width=".8"/>')
# thermometer
tx, ty = cx0+88, cy0-26
cl.append(f'<rect x="{tx-5}" y="{ty}" width="10" height="52" rx="5" fill="#fff" stroke="#9aa9b6" stroke-width="1.4"/><circle cx="{tx}" cy="{ty+58}" r="9" fill="#e5483d" stroke="#a9281f" stroke-width="1.2"/><rect x="{tx-2.2}" y="{ty+14}" width="4.4" height="44" rx="2.2" fill="#e5483d"/>')
cl.append("".join(f'<path d="M{tx+8} {ty+6+i*9} h5" stroke="#8b99a6" stroke-width="1.2"/>' for i in range(5)))
cl.append('</g>')
A("".join(cl))

# ---------------------------------------------------------------- whole-plant brace (part: plant)
bx = 62
pl = ['<g class="part" data-part="plant">']
pl.append(f'<rect x="6" y="60" width="60" height="380" fill="transparent"/>')
pl.append(f'<path d="M{bx} 70 Q{bx-18} 70 {bx-18} 92 L{bx-18} 222 Q{bx-18} 250 {bx} 250 Q{bx-18} 250 {bx-18} 278 L{bx-18} 410 Q{bx-18} 432 {bx} 432" fill="none" stroke="#7d6a2a" stroke-width="3.2" stroke-linecap="round"/>')
pl.append('</g>')
A("".join(pl))

# ---------------------------------------------------------------- labels
def pill(part, x, y, text, w, anchor="start", leader=None):
    # (x, y) = left, vertical centre of the pill
    g = [f'<g class="part plab" data-part="{part}" tabindex="0" role="button" aria-label="{text}: show its loci">']
    if leader:
        g.append(f'<path d="{leader}" fill="none" stroke="#7d6a2a" stroke-width="1.3" stroke-dasharray="1 4" stroke-linecap="round"/>')
    g.append(f'<rect x="{x}" y="{y-14}" width="{w}" height="28" rx="14"/>')
    g.append(f'<text x="{x+w/2}" y="{y+5}" text-anchor="middle">{text}</text></g>')
    return "".join(g)
labels = [
    pill("spike", 548, 52, "Spike", 70, leader="M548 52 C520 52 505 70 490 82"),
    pill("time", 112, 158, "Flowering time", 130, leader="M178 144 L178 132"),
    pill("stress", 704, 176, "Abiotic stress", 124, leader="M766 162 L766 150"),
    pill("grain", 767, 392, "Grain", 70),
    pill("leaf", 76, 412, "Leaves", 78, leader="M154 408 C170 402 182 394 192 384"),
    pill("stem", 608, 430, "Stem and tillers", 140, leader="M608 424 C585 416 560 400 528 388"),
    pill("plant", 74, 250, "Whole plant", 106, leader="M62 250 L74 250"),
    pill("root", 560, 520, "Roots and crown", 136, leader="M560 516 C530 506 500 500 480 494"),
]
A('<g class="plabels">' + "".join(labels) + '</g>')
A('</svg>')
open("plant_scene.svg", "w").write("\n".join(out))
print(len("\n".join(out)))
