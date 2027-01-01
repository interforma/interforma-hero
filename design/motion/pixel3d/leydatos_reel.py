"""Reel «Punto explica · La ley de datos se movió» en «píxeles 3D» (27 s, 1080×1920, 30 fps).
Día de verano en los cerros de Viña: un calendario de vóxeles marca 1 de diciembre de 2026; las hojas vuelan
hasta el 15 de octubre de 2027 (Ley 21.855, Diario Oficial 23/11/2026, posterga la Ley 21.719). No son
vacaciones: tres pasos para partir en enero, con Doña Rosa detrás de su mostrador. Cierre en Umbra.
Punto según DESIGN.md §4 y src/lib/punto.ts (sin boca ni brazos, expresiones oficiales). El gato aparece
en todo el video. Uso: python3 leydatos_reel.py <salida> [t1,t2,...]   (sin tiempos = 810 cuadros)"""
import math, os, sys, random
import numpy as np
import cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont
_argv = sys.argv; sys.argv = [_argv[0], '/tmp/_nav_unused']
import navidad_reel as N
import anonuevo_reel as A
sys.argv = _argv

W, H, FPS, DUR = 1080, 1920, 30, 27.0
OUT = sys.argv[1] if len(sys.argv) > 1 else 'frames_ld'
hx, mixc, clamp, prog, eout, eback = N.hx, N.mixc, N.clamp, N.prog, N.eout, N.eback
INK, E, PAPEL, CIELO, E800, GOLD, SAGE, SAGE2, SAGE_D = N.INK, N.E, N.PAPEL, N.CIELO, N.E800, N.GOLD, N.SAGE, N.SAGE2, N.SAGE_D
PIEDRA, PIEDRA_C, WOOD, WOOD_D = hx('#BEB8AE'), hx('#E4E3DF'), hx('#C9A27E'), hx('#A9825F')
rnd = random.Random(2912)

# ---------- tiempos ----------
FLIPS = [3.4, 3.95, 4.25, 4.5, 4.72, 4.92, 5.12, 5.32, 5.55, 5.85]   # 10 hojas: DIC 2026 → OCT 2027
T_FLIP = .75
T_LAND = FLIPS[-1] + .6          # queda el 15 de octubre
T_SLIDE, T_STEPS = 12.0, (12.8, 15.4, 18.0)
T_OUT = 21.4

# ---------- fuentes ----------
_FC = {}
def font(kind, size, weight=600):
    key = (kind, size, weight)
    if key not in _FC:
        name = {'outfit': 'outfit-latin-wght-normal', 'manrope': 'manrope-latin-wght-normal', 'mono': 'jetbrains-mono-latin-400-normal'}[kind]
        f = ImageFont.truetype(f'{N.FONTS}/{name}.ttf', size)
        if kind != 'mono':
            try: f.set_variation_by_axes([weight])
            except Exception: pass
        _FC[key] = f
    return _FC[key]

def rgba(col, a=1.0): return tuple(int(c*255) for c in col) + (int(255*clamp(a)),)

# ---------- hojas del calendario (textura de 270×330 = 9×11 unidades) ----------
TW, TH = 270, 330
PAGES = [('DICIEMBRE', '2026', '1', 'MARTES')] + [(m, '2027', '1', '') for m in
         ('ENERO', 'FEBRERO', 'MARZO', 'ABRIL', 'MAYO', 'JUNIO', 'JULIO', 'AGOSTO', 'SEPTIEMBRE')] + [('OCTUBRE', '2027', '15', 'VIERNES')]
_KEEP = []
def page_surface(month, year, day, wd, circled=False):
    im = Image.new('RGB', (TW, TH), rgba(PAPEL)[:3]); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, TW, 92), fill=rgba(E)[:3])
    f = font('outfit', 40)
    while d.textlength(month, font=f) > TW - 30: f = font('outfit', f.size - 2)
    d.text(((TW - d.textlength(month, font=f))/2, 10), month, font=f, fill=rgba(PAPEL)[:3])
    fy = font('mono', 22); d.text(((TW - d.textlength(year, font=fy))/2, 58), year, font=fy, fill=rgba(INK)[:3])
    fd = font('outfit', 150 if len(day) == 1 else 132)
    bx = d.textbbox((0, 0), day, font=fd); dw = bx[2] - bx[0]
    d.text(((TW - dw)/2 - bx[0], 205 - (bx[1] + bx[3])/2), day, font=fd, fill=rgba(INK)[:3])
    if circled:
        d.ellipse((TW/2 - 96, 205 - 84, TW/2 + 96, 205 + 84), outline=rgba(E)[:3], width=9)
    if wd:
        fw = font('mono', 22); d.text(((TW - d.textlength(wd, font=fw))/2, 294), wd, font=fw, fill=rgba(E800)[:3])
    for x in range(0, TW, 30): d.line((x, 92, x, 98), fill=rgba(PIEDRA)[:3], width=2)
    arr = np.array(im.convert('RGBA'))[:, :, [2, 1, 0, 3]].copy()
    data = bytearray(arr.tobytes()); _KEEP.append(data)
    return cairo.ImageSurface.create_for_data(data, cairo.FORMAT_ARGB32, TW, TH, TW*4)
TEX = [page_surface(*p) for p in PAGES]
TEX_CIRCLED = page_surface(*PAGES[-1], circled=True)

# ---------- vóxeles del calendario (frente en z = .5) ----------
CAL = []
for i in range(-4, 5):
    for j in range(11):
        for k in (0, -1):
            if k == -1: col = E800 if j >= 8 else PIEDRA
            elif j >= 8: col = E
            else: col = PAPEL if j % 2 else PIEDRA_C
            CAL.append([(i, j + .5, k), col, .2 + j/11*1.0 + rnd.random()*.4,
                        (rnd.uniform(-12, 12), rnd.uniform(16, 26), rnd.uniform(-6, 6)), rnd.uniform(-3, 3)])
RINGS = [(-2.5, 11.25, .1), (2.5, 11.25, .1)]
GROUND = [(i, k) for i in range(-8, 9) for k in range(-3, 5) if i*i/70 + (k - .5)**2/14 <= 1]

# ---------- fondo: cielo de verano, mar y cerros de Viña ----------
SKY_T, SKY_B = hx('#CFE5EF'), hx('#F4F1EA')
SEA, SEA_L = hx('#9FC3D3'), hx('#B9D5E1')
FAR, MID, NEAR = mixc(CIELO, PIEDRA, .45), mixc(SAGE, PIEDRA_C, .25), mixc(SAGE2, SAGE, .3)
HOUSE_COLS = [PAPEL, CIELO, mixc(E, PAPEL, .55), mixc(GOLD, PAPEL, .45), PIEDRA_C, mixc(SAGE, PAPEL, .4)]
HOUSES = []
for n in range(26):
    x = n*62 - 120 + rnd.uniform(-14, 14)
    HOUSES.append((x, rnd.choice([44, 52, 60]), rnd.choice([40, 50, 62]), HOUSE_COLS[n % 6], rnd.random()))
CLOUDS = [(rnd.uniform(0, W), rnd.uniform(560, 900), rnd.uniform(.7, 1.2)) for _ in range(4)]
GULLS = [(rnd.uniform(0, W), rnd.uniform(700, 1000), rnd.random()*6.28) for _ in range(3)]

def ridge(x, base, amp, f1, f2, ph):
    return base - amp*(.55 + .25*math.sin(x*f1 + ph) + .2*math.sin(x*f2 + ph*1.7))

def background(ctx, t, pan):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *SKY_T); g.add_color_stop_rgb(.62, *SKY_B); g.add_color_stop_rgb(1, *SKY_B)
    ctx.set_source(g); ctx.paint()
    # sol de píxeles
    sx, sy = 905 - 30*pan, 720
    glow = cairo.RadialGradient(sx, sy, 0, sx, sy, 300); glow.add_color_stop_rgba(0, *GOLD, .35); glow.add_color_stop_rgba(1, *GOLD, 0)
    ctx.set_source(glow); ctx.paint(); N.pix_disc(ctx, sx, sy, 70, mixc(GOLD, PAPEL, .25), 1, 14)
    # nubes de píxeles
    for (x0, y0, s) in CLOUDS:
        x = (x0 + t*14*s - 60*pan) % (W + 400) - 200
        for b in range(-2, 3):
            N.pix_disc(ctx, x + b*46*s, y0 - (18 if b in (-1, 0) else 0)*s, 44*s*(1 - .18*abs(b)), PAPEL, .9, 12)
    # gaviotas
    ctx.set_source_rgba(*INK, .55); ctx.set_line_width(4); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for (x0, y0, ph) in GULLS:
        x = (x0 + t*40 - 80*pan) % (W + 100) - 50; y = y0 + 10*math.sin(t*1.5 + ph); w = 7*math.sin(t*6 + ph)
        ctx.move_to(x - 16, y - w); ctx.line_to(x, y); ctx.line_to(x + 16, y - w); ctx.stroke()
    # mar en el horizonte
    ctx.set_source_rgb(*SEA); ctx.rectangle(0, 1180, W, 200); ctx.fill()
    ctx.set_source_rgba(*SEA_L, .9)
    for n in range(14):
        x = (n*97 + t*20) % (W + 60) - 30; ctx.rectangle(round(x/4)*4, 1196 + (n % 4)*14, 34, 4)
    ctx.fill()
    # cerro lejano (más lento) y cerro medio con casas
    for (base, amp, col, f1, f2, ph, sp) in ((1260, 210, FAR, .004, .011, .4, 80), (1380, 230, MID, .006, .013, 2.1, 200)):
        off = sp*pan
        ctx.set_source_rgb(*col); ctx.move_to(-10, H)
        for x in range(-10, W + 20, 20): ctx.line_to(x, round(ridge(x + off, base, amp, f1, f2, ph)/6)*6)
        ctx.line_to(W + 20, H); ctx.close_path(); ctx.fill()
    off = 200*pan
    for (x0, w, h, col, r) in HOUSES:
        x = (x0 - off) % (W + 240) - 120
        yb = ridge(x + off, 1380, 230, .006, .013, 2.1) + 26
        X, Y = round((x - w/2)/4)*4, round((yb - h)/4)*4
        ctx.set_source_rgb(*col); ctx.rectangle(X, Y, w, h); ctx.fill()
        ctx.set_source_rgb(*mixc(E800, PIEDRA, .35)); ctx.move_to(X - 6, Y); ctx.line_to(X + w/2, Y - 18); ctx.line_to(X + w + 6, Y); ctx.close_path(); ctx.fill()
        ctx.set_source_rgba(*INK, .55); ctx.rectangle(X + 10, Y + 12, 10, 10); ctx.fill()
        if r > .5: ctx.rectangle(X + w - 20, Y + 12, 10, 10); ctx.fill()
    # suelo cercano (más rápido)
    ctx.set_source_rgb(*NEAR); ctx.move_to(-10, H)
    for x in range(-10, W + 20, 20): ctx.line_to(x, round((1470 - 30*math.sin((x + 420*pan)*.004))/6)*6)
    ctx.line_to(W + 20, H); ctx.close_path(); ctx.fill()

# ---------- Punto (las nueve expresiones de src/lib/punto.ts) ----------
def punto(ctx, x, y, r, look=(0, 0), mood='atento', t=0.0, blink=1.0, shadow=True, a_dots=1.0):
    if shadow:
        ctx.save(); ctx.set_source_rgba(0, 0, 0, .2); ctx.translate(x, y + r + 12); ctx.scale(r*.85, r*.85*.25); ctx.arc(0, 0, 1, 0, 6.283); ctx.fill(); ctx.restore()
    f = r/72.0
    X = lambda u: x + (u - 100)*f + look[0]*r*.08; Y = lambda v: y + (v - 108)*f + look[1]*r*.08
    AX = lambda u: x + (u - 100)*f; AY = lambda v: y + (v - 108)*f
    ctx.set_source_rgb(*E); ctx.arc(x, y, r, 0, 6.283); ctx.fill()
    ctx.set_source_rgb(*INK); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    def oval(cx_, cy_, w, h, b=True):
        ctx.save(); ctx.translate(X(cx_), Y(cy_)); ctx.scale(w*f, h*f*(blink if b else 1)); ctx.arc(0, 0, 1, 0, 6.283); ctx.restore(); ctx.fill()
    def seg(x1, y1, x2, y2, lw, absolute=False):
        P, Q = (AX, AY) if absolute else (X, Y)
        ctx.set_line_width(lw*f); ctx.move_to(P(x1), Q(y1)); ctx.line_to(P(x2), Q(y2)); ctx.stroke()
    if mood == 'escucha':
        oval(70, 104, 9, 16); oval(104, 104, 9, 16)
    elif mood == 'piensa':
        oval(94, 92, 9, 16); oval(126, 92, 9, 16)
        for n, (cx_, cy_, rr) in enumerate(((160, 40, 5), (174, 24, 6.5), (190, 8, 8))):
            k = clamp(a_dots*3 - n)
            if k > 0: ctx.arc(AX(cx_), AY(cy_), rr*f*eback(k), 0, 6.283); ctx.fill()
    elif mood == 'trabaja':
        seg(74, 104, 90, 104, 8); seg(110, 104, 126, 104, 8)
    elif mood == 'sorpresa':
        for cx_ in (80, 120): ctx.arc(X(cx_), Y(98), 13*f, 0, 6.283); ctx.fill()
        for (x1, y1, x2, y2) in ((100, 22, 100, 10), (70, 28, 64, 18), (130, 28, 136, 18)): seg(x1, y1, x2, y2, 4, True)
    elif mood == 'celebra':
        ctx.set_line_width(7*f)
        for x0 in (70, 106):
            ctx.move_to(X(x0), Y(102)); ctx.line_to(X(x0 + 12), Y(88)); ctx.line_to(X(x0 + 24), Y(102)); ctx.stroke()
        for n, (cx_, cy_, sz) in enumerate(((20, 32, 12), (177, 25, 10))):
            k = .7 + .3*math.sin(t*7 + n*1.7)
            ctx.rectangle(AX(cx_) - sz*f*k/2, AY(cy_) - sz*f*k/2, sz*f*k, sz*f*k); ctx.fill()
        ctx.arc(AX(28), AY(150), 5*f*(.7 + .3*math.sin(t*7 + 3)), 0, 6.283); ctx.fill()
    elif mood == 'uy':
        oval(82, 114, 8, 12); oval(118, 114, 8, 12)
        gx, gy = AX(156), AY(56)
        ctx.move_to(gx, gy); ctx.curve_to(gx - 9*f, gy + 14*f, gx - 6*f, gy + 20*f, gx, gy + 20*f); ctx.curve_to(gx + 6*f, gy + 20*f, gx + 9*f, gy + 14*f, gx, gy); ctx.close_path()
        ctx.set_source_rgb(*CIELO); ctx.fill_preserve(); ctx.set_source_rgb(*INK); ctx.set_line_width(2.5*f); ctx.stroke()
    elif mood == 'duerme':
        ctx.set_line_width(7*f)
        for x0 in (66, 102): ctx.move_to(X(x0), Y(104)); ctx.curve_to(X(x0 + 10), Y(114), X(x0 + 22), Y(114), X(x0 + 32), Y(104)); ctx.stroke()
    else:   # atento / saluda
        oval(82, 100, 9, 16); oval(118, 100, 9, 16)
        if mood == 'saluda':
            k = .6 + .4*math.sin(t*9)
            for (x1, y1, x2, y2) in ((172, 40, 182, 30), (178, 58, 192, 55), (158, 28, 161, 15)):
                seg(x1, y1, x1 + (x2 - x1)*k, y1 + (y2 - y1)*k, 4, True)

def blink_at(t, ph=0.0): return .15 if (t + ph) % 2.7 < .09 else 1.0

# ---------- utilidades de dibujo ----------
def draw_items(ctx, items, alpha=1.0):
    items.sort(key=lambda it: it[0]); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    for _, polys in items:
        for pts, col in polys:
            ctx.move_to(*pts[0])
            for p in pts[1:]: ctx.line_to(*p)
            ctx.close_path(); ctx.set_source_rgba(*col, alpha); ctx.fill_preserve(); ctx.set_source_rgba(*INK, .3*alpha); ctx.set_line_width(1.2); ctx.stroke()

def quad_tex(ctx, surf, P0, P1, P3, alpha, back_col=None):
    """Pinta una hoja (textura TW×TH) en el paralelogramo P0 (sup. izq.), P1 (sup. der.), P3 (inf. izq.)."""
    ax, ay = P1[0] - P0[0], P1[1] - P0[1]; bx, by = P3[0] - P0[0], P3[1] - P0[1]
    det = ax*by - ay*bx
    if abs(det) < 40: return
    if det < 0 or back_col is not None and det < 0:
        pts = [P0, P1, (P1[0] + bx, P1[1] + by), P3]
        ctx.move_to(*pts[0])
        for p in pts[1:]: ctx.line_to(*p)
        ctx.close_path(); ctx.set_source_rgba(*PIEDRA_C, alpha); ctx.fill_preserve(); ctx.set_source_rgba(*INK, .35*alpha); ctx.set_line_width(2); ctx.stroke()
        return
    ctx.save()
    ctx.transform(cairo.Matrix(ax/TW, ay/TW, bx/TH, by/TH, P0[0], P0[1]))
    ctx.rectangle(0, 0, TW, TH); ctx.clip()
    ctx.set_source_surface(surf, 0, 0); ctx.get_source().set_filter(cairo.FILTER_NEAREST)
    ctx.paint_with_alpha(alpha); ctx.restore()

def cat_at(ctx, x, y, s, k, t, paw=0.0, paw_dir=-1):
    if k <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    if paw > 0:
        ctx.set_source_rgb(*hx('#7B7068')); ctx.set_line_width(22); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(-30*paw_dir*-1, -70); ctx.line_to(paw_dir*(40 + 110*paw), -90 - 70*paw); ctx.stroke()
    N.cat_full(ctx, 0, 0, k, t); ctx.restore()

# ---------- calendario ----------
def n_started(t): return sum(1 for f in FLIPS if t >= f)

def calendar(ctx, t, ang, cx, cy, sc):
    P = lambda p: N.project(p, ang, cx, cy, sc)[:2]
    items = []
    for (i, k) in GROUND:
        base = mixc(SAGE, PAPEL, .35) if (i + k) % 2 else mixc(SAGE2, PAPEL, .3)
        if abs(k - .5) < 1 and abs(i) < 6: base = mixc(hx('#E9D9B5'), PAPEL, .3 if (i + k) % 2 else .1)
        items.append(N.cube_polys((i, -.5, k), 1, base, ang, cx, cy, sc))
    for (pos, col, t0, (ox, oy, oz), sp) in CAL:
        u = prog(t, t0, t0 + .9)
        if u <= 0: continue
        e = eback(u)
        p = (ox + (pos[0] - ox)*e, oy + (pos[1] - oy)*e, oz + (pos[2] - oz)*e)
        items.append(N.cube_polys(p, (.35 + .65*eout(u))*.98, mixc(PAPEL, col, eout(prog(t, t0 + .3, t0 + .9))), ang, cx, cy, sc, spin=sp*(1 - eout(u))))
    rk = eout(prog(t, 1.4, 1.9))
    if rk > 0:
        for r in RINGS: items.append(N.cube_polys((r[0], r[1] + 2*(1 - rk), r[2]), .7*rk, INK, ang, cx, cy, sc))
    draw_items(ctx, items)
    # hoja de abajo (la que queda a la vista)
    a = prog(t, 1.7, 2.3)
    if a > 0:
        idx = min(n_started(t), len(PAGES) - 1)
        surf = TEX[idx]
        quad_tex(ctx, surf, P((-4.5, 11, .52)), P((4.5, 11, .52)), P((-4.5, 0, .52)), a)
        if idx == len(PAGES) - 1:
            c = prog(t, T_LAND + .2, T_LAND + .5)
            if c > 0: quad_tex(ctx, TEX_CIRCLED, P((-4.5, 11, .52)), P((4.5, 11, .52)), P((-4.5, 0, .52)), c*a)
    # hojas que vuelan
    for kf, t0 in enumerate(FLIPS):
        u = prog(t, t0, t0 + T_FLIP)
        if u <= 0 or u >= 1: continue
        th = math.pi*1.08*eout(min(1, u*1.25))
        side = -1 if kf % 2 else 1
        def fp(x, y):
            r = y - 11
            return P((x + side*6*u*u, 11 + r*math.cos(th) + 5*u*u, .52 - r*math.sin(th) + 2.5*u))
        quad_tex(ctx, TEX[kf], fp(-4.5, 11), fp(4.5, 11), fp(-4.5, 0), 1 - prog(u, .6, 1))

def calendar_outro(ctx, t, k):
    """Cierre: el calendario chico con el 15 de octubre de 2027 marcado, sin piso, para acompañar sin tapar."""
    if k <= 0: return
    ang = .3*math.sin(t*.6) - .15
    cx, cy, sc = 330, 1330 - 40*(1 - k), 40*(.6 + .4*k)
    P = lambda p: N.project(p, ang, cx, cy, sc)[:2]
    items = [N.cube_polys(pos, .98, col, ang, cx, cy, sc) for (pos, col, t0, o, sp) in CAL]
    for r in RINGS: items.append(N.cube_polys(r, .7, INK, ang, cx, cy, sc))
    draw_items(ctx, items, k)
    quad_tex(ctx, TEX[len(PAGES) - 1], P((-4.5, 11, .52)), P((4.5, 11, .52)), P((-4.5, 0, .52)), k)
    c = prog(t, T_OUT + 1.6, T_OUT + 2.0)
    if c > 0: quad_tex(ctx, TEX_CIRCLED, P((-4.5, 11, .52)), P((4.5, 11, .52)), P((-4.5, 0, .52)), c*k)

# ---------- mostrador de Doña Rosa ----------
def counter_items(ang, cx, cy, sc):
    items = []
    for i in range(8):
        for j in (0, 1):
            items.append(N.cube_polys((i - 3.5, j + .5, 0), 1, WOOD if (i + j) % 2 else WOOD_D, ang, cx, cy, sc))
    for i in range(8):
        items.append(N.cube_polys((i - 3.5, 2.1, 0), 1.02, mixc(WOOD, PAPEL, .35), ang, cx, cy, sc))
    return items

# ---------- textos ----------
PH = [(.3, 3.25, [('¿Corriste para llegar', 'L'), ('al 1 de diciembre?', 'E')]),
      (3.45, 6.35, [('La ley de datos', 'L'), ('personales', 'L'), ('se movió.', 'E')]),
      (6.55, 9.65, [('Nueva fecha:', 'L'), ('15 de octubre', 'E'), ('de 2027.', 'E')]),
      (9.85, 12.2, [('No son vacaciones:', 'L'), ('son 9 meses y medio', 'E'), ('para ordenar la casa.', 'E')]),
      (12.45, T_OUT - .1, [('Tres pasos para', 'L'), ('partir en enero', 'E')])]
CARDS = [('1', 'Haz el inventario', 'Qué datos de clientes guardas y dónde: planillas, WhatsApp, correo.'),
         ('2', 'Revisa para qué', 'Para qué usas cada dato y con qué permiso lo pediste.'),
         ('3', 'Ordena las llaves', 'Quién entra a cada dato y quién responde si un cliente pregunta.')]

def fit_text(d, xy, s, size, col, a, kind='outfit', weight=600, maxw=952):
    if a <= 0: return
    f = font(kind, size, weight)
    while d.textlength(s, font=f) > maxw and size > 20:
        size -= 2; f = font(kind, size, weight)
    d.text(xy, s, font=f, fill=rgba(col, a))

def wrap(d, s, f, maxw):
    lines, cur = [], ''
    for w in s.split():
        nxt = (cur + ' ' + w).strip()
        if d.textlength(nxt, font=f) <= maxw: cur = nxt
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def chip(d, x, y, s, bg, fg, a, size=30, pad=32, h=64):
    if a <= 0: return
    f = font('mono', size); w = d.textlength(s, font=f) + 2*pad
    d.rounded_rectangle((x, y, x + w, y + h), h//2, fill=rgba(bg, a)); d.text((x + pad, y + (h - size)/2 - 3), s, font=f, fill=rgba(fg, a))

def bubble(d, x, y, w, s, a, tail_x):
    if a <= 0: return
    f = font('manrope', 40, 700); h = 96
    d.rounded_rectangle((x, y, x + w, y + h), 28, fill=rgba(PAPEL, a), outline=rgba(INK, a), width=4)
    d.polygon([(tail_x - 18, y + h - 2), (tail_x + 18, y + h - 2), (tail_x + 4, y + h + 30)], fill=rgba(PAPEL, a))
    d.line([(tail_x - 18, y + h), (tail_x + 4, y + h + 30), (tail_x + 18, y + h)], fill=rgba(INK, a), width=4)
    d.text((x + (w - d.textlength(s, font=f))/2, y + 22), s, font=f, fill=rgba(INK, a))

def text_layer(t, out):
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    chip(d, 64, 100, 'PUNTO EXPLICA · LEY DE DATOS', E, INK, prog(t, .2, .6))
    if t < T_OUT:
        for a0, b0, lines in PH:
            for i, (s, c) in enumerate(lines):
                k = min(eout(prog(t, a0 + i*.12, a0 + i*.12 + .4)), 1 - prog(t, b0 - .25, b0))
                if k <= 0: continue
                fit_text(d, (64, 230 + i*100 + 18*(1 - k)), s, 88, E800 if c == 'E' else INK, k)
        # fuente en pantalla
        k = min(eout(prog(t, 7.0, 7.4)), 1 - prog(t, 11.9, 12.2))
        chip(d, 64, 560, 'LEY 21.855 · DIARIO OFICIAL 23/11/2026', PIEDRA_C, INK, k, 24, 24, 52)
        # tarjetas de los tres pasos
        for n, (num, title, body) in enumerate(CARDS):
            k = eout(prog(t, T_STEPS[n], T_STEPS[n] + .45))
            if k <= 0: continue
            x0, y0 = 64 + 70*(1 - k), 500 + n*236
            cur = n == 2 or t < T_STEPS[n + 1]
            d.rounded_rectangle((x0, y0, x0 + 952, y0 + 212), 28, fill=rgba(PAPEL, k*.97), outline=rgba(E if cur else PIEDRA, k), width=5 if cur else 3)
            d.rounded_rectangle((x0 + 28, y0 + 28, x0 + 136, y0 + 136), 18, fill=rgba(E, k))
            fn = font('outfit', 76); bw = d.textlength(num, font=fn)
            d.text((x0 + 82 - bw/2, y0 + 34), num, font=fn, fill=rgba(INK, k))
            d.text((x0 + 164, y0 + 26), title, font=font('outfit', 52), fill=rgba(INK, k))
            fb = font('manrope', 33, 500)
            for li, line in enumerate(wrap(d, body, fb, 760)[:2]):
                d.text((x0 + 164, y0 + 98 + li*46), line, font=fb, fill=rgba(INK, k))
        # Doña Rosa pregunta y después se anima
        k1 = min(eout(prog(t, 13.3, 13.6)), 1 - prog(t, 15.0, 15.3))
        bubble(d, 520, 1262, 500, '¿Y esto me toca a mí?', k1, 870)
        k2 = min(eout(prog(t, 19.2, 19.5)), 1 - prog(t, 21.0, 21.3))
        bubble(d, 560, 1262, 460, '¡Parto en enero!', k2, 870)
    else:
        k1, k2, k3, k4 = [eout(prog(t, T_OUT + x, T_OUT + x + .5)) for x in (.4, 1.0, 2.0, 2.8)]
        fit_text(d, (64, 250 + 20*(1 - k1)), 'La ley se movió.', 104, PAPEL, k1)
        fit_text(d, (64, 390 + 20*(1 - k2)), 'Tus datos no', 84, E, k2)
        fit_text(d, (64, 486 + 20*(1 - k2)), 'se ordenan solos.', 84, E, k2)
        chip(d, 150, 800 + 10*(1 - k3), 'NUEVA FECHA · LEY 21.719', mixc(INK, PIEDRA, .18), PIEDRA, prog(t, T_OUT + 1.8, T_OUT + 2.3), 24, 24, 50)
        fit_text(d, (64, 1430 + 20*(1 - k3)), '¿Sabes dónde están', 56, PAPEL, k3, 'manrope', 700)
        fit_text(d, (64, 1498 + 20*(1 - k3)), 'los datos de tus clientes?', 56, PAPEL, k3, 'manrope', 700)
        fit_text(d, (64, 1640), 'Información general, no es asesoría legal.', 26, PIEDRA, k4, 'manrope', 500)
        fit_text(d, (64, 1700), 'Te ayudamos con el inventario', 40, PAPEL, k4, 'manrope', 700)
        fit_text(d, (64, 1764), 'interforma.digital', 30, E, k4, 'mono')
    return img

# ---------- cuadro ----------
def frame(t):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(surf)
    pan = eout(prog(t, T_SLIDE, T_SLIDE + 1.0))
    out = eout(prog(t, T_OUT, T_OUT + .6))
    background(ctx, t, pan)
    # calendario (sale por la izquierda cuando empiezan los pasos)
    ang = .26*math.sin(t*.5) + .08
    ccx, ccy, sc = 540 - 1150*pan, 1490, 56*(.94 + .06*eout(prog(t, 0, 3)))
    if ccx > -500:
        calendar(ctx, t, ang, ccx, ccy, sc)
        # el gato: abajo a la derecha, manotea una hoja y después sube al calendario
        if t < 6.75:
            paw = math.sin(math.pi*prog(t, 4.45, 4.95))
            cat_at(ctx, 905, 1795, .82, prog(t, 2.3, 2.9), t, paw, -1)
        else:
            jx, jy = N.project((1.6, 11.0, -.4), ang, ccx, ccy, sc)[:2]
            u = eout(prog(t, 6.75, 7.25)); hop = math.sin(math.pi*prog(t, 6.75, 7.25))
            x = 905 + (jx - 905)*u; y = 1795 + (jy - 1795)*u - 260*hop
            cat_at(ctx, x, y, .82 - .12*u, 1, t)
    # mostrador de Doña Rosa (entra por la derecha)
    ck = eout(prog(t, 12.4, 13.2))
    if ck > 0:
        mx = 760 + 600*(1 - ck); my = 1890; msc = 44
        rose_mood = 'surprised' if 13.3 < t < 15.2 else 'happy' if t > 18.6 else 'neutral'
        A.person(ctx, mx + 70, 1795, .6, 'rosa', rose_mood, t, arms_up=.6*math.sin(math.pi*prog(t, 19.2, 20.2)))
        draw_items(ctx, counter_items(-.12, mx, my, msc))
        cat_at(ctx, mx - 120, 1795 - 6, .7, eout(prog(t, 13.4, 13.9)), t)
    # Punto
    if t > .8:
        u = prog(t, .8, 1.4)
        px = 190 + 12*math.sin(t*.7); py = 1700 + 480*(1 - eback(u))
        mood, look = 'atento', (.7, -.8)
        if 1.6 < t < 3.2: mood, look = 'atento', (.9, -1)
        if 3.4 < t < T_LAND: mood, look = 'sorpresa', (.6 - .4*math.sin(t*6), -1)
        if T_LAND < t < T_LAND + 1.5: mood = 'celebra'
        if T_LAND + 1.5 < t < 9.8: mood, look = 'atento', (.8, -.6)
        if 9.8 < t < 12.2: mood, look = 'piensa', (.4, -.8)
        if T_STEPS[0] < t < T_STEPS[1]: mood, look = 'trabaja', (.8, -.6)
        if T_STEPS[1] < t < T_STEPS[2]: mood, look = 'escucha', (1, -.2)
        if T_STEPS[2] < t < 19.2: mood, look = 'atento', (.9, -.7)
        if 19.2 < t: mood = 'celebra'
        hop = 0
        if T_LAND < t < T_LAND + 1.5: hop = abs(math.sin((t - T_LAND)*6))*(1 - prog(t, T_LAND + 1.0, T_LAND + 1.5))
        if 19.2 < t < T_OUT: hop = abs(math.sin((t - 19.2)*6))*.8
        punto(ctx, px, py - 80*hop, 88, look, mood, t, blink_at(t), a_dots=prog(t, 9.9, 10.8))
    if out > 0:   # cierre en Umbra
        ctx.set_source_rgba(*INK, out); ctx.paint()
        calendar_outro(ctx, t, eout(prog(t, T_OUT + 1.0, T_OUT + 1.6)))
        if t > T_OUT + .3:
            k = eback(prog(t, T_OUT + .3, T_OUT + .9))
            pm = 'celebra' if t > T_OUT + 2.8 else 'saluda' if t > T_OUT + 1.6 else 'atento'
            hop = abs(math.sin((t - T_OUT - 2.8)*5))*.6 if t > T_OUT + 2.8 else 0
            punto(ctx, 850, 1190 + 300*(1 - k) - 70*hop, 118, (-.5, -.4), pm, t, blink_at(t, .4))
            cat_at(ctx, 640, 1330, .8, prog(t, T_OUT + 1.0, T_OUT + 1.5), t)
    arr = np.ndarray((H, W, 4), np.uint8, surf.get_data())[:, :, [2, 1, 0, 3]].copy()
    img = Image.fromarray(arr, 'RGBA'); img.alpha_composite(text_layer(t, out))
    return img.convert('RGB')

def _render(n):
    frame(n/FPS).save(f'{OUT}/f{n:05d}.jpg', quality=92)

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    if len(sys.argv) > 2:
        for n, t in enumerate(float(x) for x in sys.argv[2].split(',')):
            frame(t).save(f'{OUT}/p{n:02d}_{t:05.2f}.png')
        print('ok prueba')
    else:
        from multiprocessing import Pool
        with Pool(int(os.environ.get('PROCS', os.cpu_count() or 2))) as pool:
            pool.map(_render, range(int(DUR*FPS)), chunksize=8)
        print('ok', int(DUR*FPS))
