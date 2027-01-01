"""Reel «Punto explica · Boletas de honorarios: desde hoy se retiene 16%» en «píxeles 3D» (27 s, 1080×1920, 30 fps).
Mañana del 1 de enero en la calle del barrio, con neblina costera: cielo claro, cerros lejanos y medios con casas
en capas, la fila de locales (uno con la cortina metálica abajo por el feriado y la tienda de ropa de Fer con su
toldo) y la vereda con el confeti de anoche. Una calculadora de vóxeles (cuerpo, pantalla LCD con el número,
panel solar y teclas con su signo) pasa de 15,25% a 16%, muestra la retención de una boleta de $1.000.000
($160.000) y, cuando el gato pisa una tecla, el 17% de 2028. Fer pregunta por la boleta del fotógrafo y al final
tiene su planilla al día. Tres pasos; cierre en Umbra con la calculadora en miniatura y el chip de la fuente
(SII · Ley 21.133). Punto según DESIGN.md §4 y src/lib/punto.ts (sin boca ni brazos, expresiones oficiales).
El gato aparece en todo el video. Caso de ejemplo: Fer es un personaje.
Uso: python3 honorarios_reel.py <salida> [t1,t2,...]"""
import math, os, sys, random
import numpy as np
import cairocffi as cairo
from PIL import Image, ImageDraw
_argv = sys.argv; sys.argv = [_argv[0], '/tmp/_nav_unused']
import navidad_reel as N
import anonuevo_reel as A
import leydatos_reel as LD
import inventario_reel as IV
sys.argv = _argv

W, H, FPS, DUR = 1080, 1920, 30, 27.0
OUT = sys.argv[1] if len(sys.argv) > 1 else 'frames_hon'
hx, mixc, clamp, prog, eout, eback = N.hx, N.mixc, N.clamp, N.prog, N.eout, N.eback
INK, E, PAPEL, CIELO, E800, GOLD, SAGE, SAGE2 = N.INK, N.E, N.PAPEL, N.CIELO, N.E800, N.GOLD, N.SAGE, N.SAGE2
PIEDRA, PIEDRA_C, WOOD, WOOD_D = LD.PIEDRA, LD.PIEDRA_C, LD.WOOD, LD.WOOD_D
METAL = IV.METAL
font, rgba, chip, bubble, fit_text, draw_items, cat_at, punto, blink_at = (
    LD.font, LD.rgba, LD.chip, LD.bubble, LD.fit_text, LD.draw_items, LD.cat_at, LD.punto, LD.blink_at)
box_polys = IV.box_polys
rnd = random.Random(101)

# ---------- tiempos ----------
T_PCT = 4.0                  # 15,25% → 16%
T_AMT = 7.6                  # la pantalla muestra la retención de $1.000.000
T_PAW = 11.3                 # el gato pisa una tecla → 17% (2028)
T_BACK = 14.0                # vuelve a 16% (2027)
T_CARDS = (15.0, 16.6, 18.2)
T_HAPPY = 19.6
T_OUT = 21.5

# ---------- pantalla LCD (textura) ----------
LW, LH = 560, 200
LCD, LCD_INK = mixc(SAGE, PAPEL, .42), mixc(INK, SAGE2, .15)
_KEEP, _LCD = [], {}
def lcd_surface(main, small):
    key = (main, small)
    if key in _LCD: return _LCD[key]
    im = Image.new('RGB', (LW, LH), rgba(LCD)[:3]); d = ImageDraw.Draw(im)
    for y in range(0, LH, 6): d.line((0, y, LW, y), fill=rgba(mixc(LCD, SAGE2, .12))[:3])   # trama del LCD
    if small: d.text((22, 16), small, font=font('mono', 26), fill=rgba(mixc(LCD_INK, LCD, .2))[:3])
    if main:
        f = font('outfit', 124)
        while d.textlength(main, font=f) > LW - 44: f = font('outfit', f.size - 4)
        bx = d.textbbox((0, 0), main, font=f)
        d.text((LW - 24 - bx[2], 118 - (bx[1] + bx[3])/2 + 14), main, font=f, fill=rgba(LCD_INK)[:3])
    arr = np.array(im.convert('RGBA'))[:, :, [2, 1, 0, 3]].copy()
    data = bytearray(arr.tobytes()); _KEEP.append(data)
    s = cairo.ImageSurface.create_for_data(data, cairo.FORMAT_ARGB32, LW, LH, LW*4)
    _LCD[key] = s
    return s

def quad(ctx, surf, w, h, P0, P1, P3, alpha):
    ax, ay = P1[0] - P0[0], P1[1] - P0[1]; bx, by = P3[0] - P0[0], P3[1] - P0[1]
    if abs(ax*by - ay*bx) < 40: return
    ctx.save(); ctx.transform(cairo.Matrix(ax/w, ay/w, bx/h, by/h, P0[0], P0[1]))
    ctx.rectangle(0, 0, w, h); ctx.clip(); ctx.set_source_surface(surf, 0, 0); ctx.get_source().set_filter(cairo.FILTER_GOOD)
    ctx.paint_with_alpha(alpha); ctx.restore()

def display_state(t):
    """(texto grande, etiqueta chica) de la pantalla; None = pantalla en blanco (parpadeo al cambiar)."""
    if t < 1.9: return None
    for tc in (T_PCT, T_AMT, T_PAW + .2, T_BACK):
        if tc <= t < tc + .14: return ('', '')
    if t < T_PCT: return ('15,25%', 'RET. 2026')
    if t < T_AMT: return ('16%', 'RET. 2027')
    if t < T_PAW + .2: return ('160.000', '$1.000.000 × 16%')
    if t < T_BACK: return ('17%', 'RET. 2028')
    return ('16%', 'RET. 2027')

# ---------- calculadora de vóxeles (frente en z = .5) ----------
BODY = []    # [pos, col, t0, origen, giro]
BODY_C, BODY_D = mixc(INK, PIEDRA, .32), mixc(INK, PIEDRA, .22)
for i in range(-3, 4):
    for j in range(10):
        for k in (0, -1):
            col = BODY_C if (i + j) % 2 else BODY_D
            if k == -1: col = mixc(col, INK, .25)
            BODY.append([(i, j + .5, k), col, .2 + j/10*1.0 + rnd.random()*.4,
                         (rnd.uniform(-12, 12), rnd.uniform(16, 26), rnd.uniform(-6, 6)), rnd.uniform(-3, 3)])
COLX = (-2.175, -.725, .725, 2.175)
ROWY = (5.55, 4.4, 3.25, 2.1, .95)
KEYS = []    # (signo, x, y, ancho, alto, color, color del signo)
for c, s in enumerate(('C', '%', '÷', '×')):
    KEYS.append((s, COLX[c], ROWY[0], 1.15, .86, E800 if s == 'C' else PIEDRA_C if s == '%' else PIEDRA, PAPEL if s == 'C' else E800 if s == '%' else INK))
for r, row in enumerate((('7', '8', '9', '−'), ('4', '5', '6', '+'), ('1', '2', '3', None))):
    for c, s in enumerate(row):
        if s: KEYS.append((s, COLX[c], ROWY[r + 1], 1.15, .86, PAPEL if c < 3 else PIEDRA, INK))
KEYS.append(('0', (COLX[0] + COLX[1])/2, ROWY[4], 2.6, .86, PAPEL, INK))
KEYS.append(('.', COLX[2], ROWY[4], 1.15, .86, PAPEL, INK))
KEYS.append(('=', COLX[3], (ROWY[3] + ROWY[4])/2, 1.15, 2.0, E, INK))
PRESS = {'%': (T_PCT - .25,), '×': (T_AMT - .55,), '=': (T_PCT - .1, T_AMT - .15, T_BACK - .15), '9': (T_PAW,), '6': (T_PAW + .08,)}

def key_depth(s, t):
    d = 0.0
    for t0 in PRESS.get(s, ()):
        d = max(d, math.sin(math.pi*prog(t, t0, t0 + .28)))
    return d

def calculator(ctx, t, ang, cx, cy, sc, build=True, alpha=1.0, state=None):
    P = lambda p: N.project(p, ang, cx, cy, sc)[:2]
    items = []
    for (pos, col, t0, (ox, oy, oz), sp) in BODY:
        u = prog(t, t0, t0 + .9) if build else 1
        if u <= 0: continue
        e = eback(u)
        p = (ox + (pos[0] - ox)*e, oy + (pos[1] - oy)*e, oz + (pos[2] - oz)*e)
        items.append(N.cube_polys(p, (.35 + .65*eout(u))*.99, mixc(PAPEL, col, eout(prog(t, t0 + .3, t0 + .9))) if build else col, ang, cx, cy, sc, spin=sp*(1 - eout(u))))
    draw_items(ctx, items, alpha)
    kb = prog(t, 1.5, 2.3) if build else 1
    if kb <= 0: return
    # marco de la pantalla, pantalla y panel solar
    rim = [box_polys((0, 7.95, .52), (6.1, 2.4, .06), mixc(INK, PIEDRA, .12), ang, cx, cy, sc)]
    draw_items(ctx, rim, alpha*kb)
    st = state if state is not None else display_state(t)
    quad(ctx, lcd_surface(*(st or ('', ''))), LW, LH, P((-2.9, 9.0, .56)), P((2.9, 9.0, .56)), P((-2.9, 6.9, .56)), alpha*kb)
    solar = [box_polys((1.6, 9.55, .52), (2.5, .42, .05), mixc(INK, E800, .18), ang, cx, cy, sc)]
    draw_items(ctx, solar, alpha*kb)
    ctx.set_source_rgba(*mixc(INK, PIEDRA, .45), alpha*kb); ctx.set_line_width(max(1, sc*.03))
    for n in range(1, 4):
        a, b = P((.35 + n*.625, 9.34, .56)), P((.35 + n*.625, 9.76, .56)); ctx.move_to(*a); ctx.line_to(*b); ctx.stroke()
    # teclas con relieve y su signo
    keys = []
    for idx, (s, x, y, w, h, col, tc) in enumerate(KEYS):
        k = eback(prog(t, 1.9 + idx*.035, 2.3 + idx*.035)) if build else 1
        if k <= 0: continue
        dz = .32*(1 - .75*key_depth(s, t))*k
        keys.append((idx, box_polys((x, y, .5 + dz/2), (w*.92, h*.92, dz), col, ang, cx, cy, sc)))
    draw_items(ctx, [kk[1] for kk in keys], alpha)
    ctx.select_font_face('JetBrains Mono', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    for idx, _ in keys:
        s, x, y, w, h, col, tc = KEYS[idx]
        dz = .32*(1 - .75*key_depth(s, t))
        px, py = P((x, y, .5 + dz + .01))
        ctx.set_font_size(sc*.62); xb, yb, ew, eh = ctx.text_extents(s)[:4]
        ctx.set_source_rgba(*tc, alpha*prog(t, 2.2, 2.6) if build else alpha)
        ctx.move_to(px - ew/2 - xb, py - eh/2 - yb); ctx.show_text(s)
    # destello de píxeles al cambiar el número
    if build:
        for tc in (T_PCT, T_AMT, T_PAW + .2, T_BACK):
            u = prog(t, tc, tc + .7)
            if 0 < u < 1:
                c0 = P((0, 7.95, .6))
                for n in range(16):
                    a = n/16*6.283 + n*.4; rr = sc*(3.3 + 2.4*eout(u)*(.6 + .4*((n*37) % 10)/10))
                    ctx.set_source_rgba(*(E if n % 2 else GOLD), (1 - u)*alpha)
                    q = 12*(1 - u) + 5
                    ctx.rectangle(round((c0[0] + math.cos(a)*rr)/6)*6, round((c0[1] + math.sin(a)*rr*.55)/6)*6, q, q); ctx.fill()

# ---------- fondo: calle del barrio, mañana del 1 de enero con neblina ----------
SKY_T, SKY_B = hx('#D5E6EE'), hx('#F3F1EC')
FAR, MID = mixc(CIELO, PAPEL, .35), mixc(SAGE, CIELO, .35)
STREET_Y = 1560
HOUSES = [(n*58 - 100 + rnd.uniform(-10, 10), rnd.choice([40, 48, 56]), rnd.choice([36, 46, 56]), LD.HOUSE_COLS[n % 6], rnd.random()) for n in range(26)]
FOG = [(rnd.uniform(0, W), rnd.uniform(640, 1020), rnd.uniform(.8, 1.4)) for _ in range(6)]
CONFETTI = [(rnd.uniform(0, W), rnd.uniform(STREET_Y + 40, H - 20), rnd.choice([E, GOLD, CIELO, E800, PAPEL]), rnd.random()*3) for _ in range(46)]
CLOTHES = [CIELO, E, SAGE2, GOLD, PAPEL, E800]

def ridge(x, base, amp, f1, ph):
    return base - amp*(.6 + .25*math.sin(x*f1 + ph) + .15*math.sin(x*f1*2.3 + ph*1.7))

def background(ctx, t):
    pan = t/DUR
    g = cairo.LinearGradient(0, 0, 0, STREET_Y); g.add_color_stop_rgb(0, *SKY_T); g.add_color_stop_rgb(.7, *SKY_B); g.add_color_stop_rgb(1, *SKY_B)
    ctx.set_source(g); ctx.paint()
    # sol bajo de la mañana, pálido entre la neblina
    sx, sy = 860 - 40*pan, 640 - 30*pan
    glow = cairo.RadialGradient(sx, sy, 0, sx, sy, 320); glow.add_color_stop_rgba(0, *GOLD, .32); glow.add_color_stop_rgba(1, *GOLD, 0)
    ctx.set_source(glow); ctx.paint(); N.pix_disc(ctx, sx, sy, 62, mixc(GOLD, PAPEL, .45), .95, 14)
    # cerros lejanos (más lentos) y medios con casas
    for (base, amp, col, f1, ph, sp) in ((1000, 200, FAR, .005, .6, 60), (1090, 170, MID, .008, 2.3, 150)):
        off = sp*pan
        ctx.set_source_rgb(*col); ctx.move_to(-10, STREET_Y)
        for x in range(-10, W + 20, 20): ctx.line_to(x, round(ridge(x + off, base, amp, f1, ph)/6)*6)
        ctx.line_to(W + 20, STREET_Y); ctx.close_path(); ctx.fill()
    off = 150*pan
    for (x0, w, h, col, r) in HOUSES:
        x = (x0 - off) % (W + 240) - 120
        yb = ridge(x + off, 1090, 170, .008, 2.3) + 24
        X, Y = round((x - w/2)/4)*4, round((yb - h)/4)*4
        ctx.set_source_rgb(*mixc(col, CIELO, .25)); ctx.rectangle(X, Y, w, h); ctx.fill()
        ctx.set_source_rgb(*mixc(E800, PIEDRA, .5)); ctx.move_to(X - 5, Y); ctx.line_to(X + w/2, Y - 14); ctx.line_to(X + w + 5, Y); ctx.close_path(); ctx.fill()
        ctx.set_source_rgba(*INK, .4); ctx.rectangle(X + 8, Y + 10, 9, 9); ctx.fill()
    # neblina que se mueve
    for (x0, y0, s) in FOG:
        x = (x0 + t*22*s) % (W + 600) - 300
        for b in range(-3, 4):
            N.pix_disc(ctx, x + b*58*s, y0 + (8 if b % 2 else 0), 46*s*(1 - .12*abs(b)), PAPEL, .42, 14)
    # fila de locales (primer plano del fondo, se mueve un poco más)
    shops(ctx, t, 260*pan*.15)

def shops(ctx, t, off):
    top = 1130
    # local de la izquierda: cortina metálica abajo (feriado)
    x0, x1 = -20 - off, 520 - off
    ctx.set_source_rgb(*PIEDRA_C); ctx.rectangle(x0, top, x1 - x0, STREET_Y - top); ctx.fill()
    ctx.set_source_rgb(*mixc(PIEDRA, INK, .1)); ctx.rectangle(x0, top, x1 - x0, 46); ctx.fill()
    sx0, sx1, sy0 = x0 + 50, x1 - 40, top + 90
    ctx.set_source_rgb(*mixc(METAL, PIEDRA, .35)); ctx.rectangle(sx0, sy0, sx1 - sx0, STREET_Y - sy0); ctx.fill()
    ctx.set_source_rgba(*mixc(PIEDRA, INK, .35), .8); ctx.set_line_width(3)
    for y in range(int(sy0) + 14, STREET_Y, 18): ctx.move_to(sx0, y); ctx.line_to(sx1, y); ctx.stroke()
    ctx.set_source_rgb(*mixc(PIEDRA, INK, .3)); ctx.rectangle(sx0 - 10, sy0 - 14, sx1 - sx0 + 20, 16); ctx.fill()
    # letrero de papel pegado en la cortina
    ctx.save(); ctx.translate(sx0 + 70, sy0 + 70); ctx.rotate(-.05)
    ctx.set_source_rgb(*PAPEL); ctx.rectangle(0, 0, 120, 74); ctx.fill()
    ctx.set_source_rgba(*INK, .7)
    for yy in (16, 32, 48): ctx.rectangle(14, yy, 92 if yy != 48 else 60, 6)
    ctx.fill(); ctx.restore()
    # tienda de ropa de Fer: toldo a rayas, vitrina con colgadores y puerta
    f0, f1 = 560 - off, 1120 - off
    ctx.set_source_rgb(*mixc(CIELO, PAPEL, .25)); ctx.rectangle(f0, top, f1 - f0, STREET_Y - top); ctx.fill()
    vx0, vy0, vx1, vy1 = f0 + 30, top + 150, f0 + 250, STREET_Y - 40
    ctx.set_source_rgb(*mixc(PAPEL, CIELO, .5)); ctx.rectangle(vx0, vy0, vx1 - vx0, vy1 - vy0); ctx.fill()
    ctx.set_source_rgb(*mixc(INK, PIEDRA, .4)); ctx.set_line_width(4); ctx.move_to(vx0 + 12, vy0 + 40); ctx.line_to(vx1 - 12, vy0 + 40); ctx.stroke()
    for n in range(5):
        hx0 = vx0 + 32 + n*40; sw = 3*math.sin(t*1.6 + n)
        ctx.set_source_rgb(*mixc(INK, PIEDRA, .4)); ctx.set_line_width(2.5); ctx.move_to(hx0, vy0 + 40); ctx.line_to(hx0 + sw, vy0 + 56); ctx.stroke()
        ctx.set_source_rgb(*CLOTHES[n % 6]); ctx.move_to(hx0 - 18 + sw, vy0 + 58); ctx.line_to(hx0 + 18 + sw, vy0 + 58); ctx.line_to(hx0 + 16 + sw, vy0 + 150); ctx.line_to(hx0 - 16 + sw, vy0 + 150); ctx.close_path(); ctx.fill()
    ctx.set_source_rgb(*WOOD_D); ctx.set_line_width(8); ctx.rectangle(vx0, vy0, vx1 - vx0, vy1 - vy0); ctx.stroke()
    ctx.set_source_rgb(*mixc(WOOD, PAPEL, .2)); ctx.rectangle(f0 + 300, top + 170, 170, STREET_Y - top - 170); ctx.fill()
    ctx.set_source_rgb(*WOOD_D); ctx.rectangle(f0 + 300, top + 170, 170, 10); ctx.fill(); ctx.arc(f0 + 448, top + 300, 7, 0, 6.283); ctx.fill()
    # toldo
    ax0, ay, ah = f0 - 10, top + 40, 66
    for n in range(12):
        ctx.set_source_rgb(*(E if n % 2 == 0 else PAPEL)); w = (f1 - f0 + 20)/12
        ctx.move_to(ax0 + n*w, ay); ctx.line_to(ax0 + (n + 1)*w, ay); ctx.line_to(ax0 + (n + 1)*w + 6, ay + ah); ctx.line_to(ax0 + n*w + 6, ay + ah); ctx.close_path(); ctx.fill()
        ctx.arc(ax0 + n*w + w/2 + 6, ay + ah, w/2, 0, math.pi); ctx.fill()
    ctx.set_source_rgb(*mixc(INK, PIEDRA, .2)); ctx.rectangle(f0 - 10, top - 6, f1 - f0 + 20, 12); ctx.fill()
    # vereda y calle
    ctx.set_source_rgb(*mixc(PIEDRA_C, PAPEL, .3)); ctx.rectangle(0, STREET_Y, W, H - STREET_Y); ctx.fill()
    ctx.set_source_rgba(*PIEDRA, .8); ctx.set_line_width(3)
    for n in range(-8, 9): ctx.move_to(540 + n*90, STREET_Y); ctx.line_to(540 + n*260, H); ctx.stroke()
    for y in (1610, 1680, 1775, 1890): ctx.move_to(0, y); ctx.line_to(W, y); ctx.stroke()
    ctx.set_source_rgb(*PIEDRA); ctx.rectangle(0, STREET_Y - 6, W, 10); ctx.fill()
    for (x, y, col, rot) in CONFETTI:
        ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.set_source_rgba(*col, .85); ctx.rectangle(-6, -3, 12, 6); ctx.fill(); ctx.restore()
    # luz de la mañana
    g = cairo.LinearGradient(0, 0, W, 0); g.add_color_stop_rgba(0, *PAPEL, 0); g.add_color_stop_rgba(1, *GOLD, .07)
    ctx.set_source(g); ctx.rectangle(0, 0, W, H); ctx.fill()

# ---------- mesa de exhibición de Fer (tapa el corte del cuerpo) ----------
def table_items(ang, cx, cy, sc):
    items = []
    for i in range(6):
        items.append(N.cube_polys((i - 2.5, .5, 0), 1, WOOD if i % 2 else WOOD_D, ang, cx, cy, sc))
        items.append(N.cube_polys((i - 2.5, 1.5, 0), 1, WOOD_D if i % 2 else WOOD, ang, cx, cy, sc))
    for i in range(6):
        items.append(N.cube_polys((i - 2.5, 2.1, 0), 1.02, mixc(WOOD, PAPEL, .35), ang, cx, cy, sc))
    for n, x in enumerate((-1.9, -.2, 1.5)):       # pilas de ropa doblada
        for j in range(3):
            col = CLOTHES[(n*2 + j) % 6]
            items.append(box_polys((x + .05*(j % 2), 2.82 + j*.36, .05), (1.45, .34, 1.0), col, ang, cx, cy, sc))
    return items

# ---------- textos ----------
PH = [(.3, 3.6, [('Hoy, 1 de enero,', 'L'), ('cambia la boleta', 'E'), ('de honorarios.', 'E')]),
      (3.8, 7.35, [('La retención sube', 'L'), ('de 15,25% a 16%.', 'E')]),
      (7.55, 11.1, [('Boleta de $1.000.000:', 'L'), ('se retienen $160.000', 'E'), ('y llegan $840.000.', 'L')]),
      (11.3, 13.9, [('¿Y en 2028?', 'L'), ('Sube a 17%.', 'E')]),
      (14.1, T_OUT - .1, [('Si pagas boletas, hoy:', 'L')])]
CARDS = [('1', 'Actualiza la tasa', 'Planilla, sistema o plantilla: 16% desde hoy.'),
         ('2', 'Acuerda bruto o líquido', 'Que cada persona sepa cuánto le llega.'),
         ('3', 'Que la cuenta se haga sola', 'Fórmulas, no memoria: cero errores.')]

def text_layer(t):
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    chip(d, 64, 100, 'PUNTO EXPLICA · 1 DE ENERO', E, INK, prog(t, .2, .6))
    if t < T_OUT:
        for a0, b0, lines in PH:
            for i, (s, c) in enumerate(lines):
                k = min(eout(prog(t, a0 + i*.12, a0 + i*.12 + .4)), 1 - prog(t, b0 - .25, b0))
                if k <= 0: continue
                fit_text(d, (64, 230 + i*100 + 18*(1 - k)), s, 88, E800 if c == 'E' else INK, k)
        k = min(eout(prog(t, 4.5, 4.9)), 1 - prog(t, 7.1, 7.35))
        chip(d, 64, 470, 'SII · LEY 21.133', INK, PAPEL, k, 26, 28, 56)
        k = min(eout(prog(t, 8.4, 8.8)), 1 - prog(t, 10.85, 11.1))
        chip(d, 64, 570, 'EN 2026 ERAN $152.500 (15,25%)', INK, PAPEL, k, 24, 26, 52)
        k = min(eout(prog(t, 11.8, 12.2)), 1 - prog(t, 13.65, 13.9))
        chip(d, 64, 470, 'SII · 17% EN 2028: TASA FINAL', INK, PAPEL, k, 26, 28, 56)
        for n, (num, title, body) in enumerate(CARDS):
            k = eout(prog(t, T_CARDS[n], T_CARDS[n] + .45))
            if k <= 0: continue
            x0, y0 = 64 + 70*(1 - k), 360 + n*172
            cur = n == 2 or t < T_CARDS[n + 1]
            d.rounded_rectangle((x0, y0, x0 + 952, y0 + 152), 26, fill=rgba(PAPEL, k*.97), outline=rgba(E if cur else PIEDRA, k), width=5 if cur else 3)
            d.rounded_rectangle((x0 + 26, y0 + 26, x0 + 126, y0 + 126), 18, fill=rgba(E, k))
            fn = font('outfit', 70); bw = d.textlength(num, font=fn)
            d.text((x0 + 76 - bw/2, y0 + 30), num, font=fn, fill=rgba(INK, k))
            fit_text(d, (x0 + 152, y0 + 22), title, 48, INK, k, maxw=770)
            fit_text(d, (x0 + 152, y0 + 88), body, 32, INK, k, 'manrope', 500, maxw=770)
        k1 = min(eout(prog(t, 8.9, 9.2)), 1 - prog(t, 10.9, 11.2))
        bubble(d, 660, 1378, 380, '¿Y al fotógrafo?', k1, 930)
        k2 = min(eout(prog(t, T_HAPPY, T_HAPPY + .3)), 1 - prog(t, T_OUT - .3, T_OUT))
        bubble(d, 660, 1378, 380, '¡Planilla al día!', k2, 930)
    else:
        k1, k2, k3, k4 = [eout(prog(t, T_OUT + x, T_OUT + x + .5)) for x in (.4, 1.0, 2.0, 2.8)]
        fit_text(d, (64, 250 + 20*(1 - k1)), 'Año nuevo,', 104, PAPEL, k1)
        fit_text(d, (64, 390 + 20*(1 - k2)), 'tasa nueva: 16%.', 84, E, k2)
        fit_text(d, (64, 486 + 20*(1 - k2)), 'Que tu planilla lo sepa.', 60, PAPEL, k2, 'manrope', 700)
        chip(d, 64, 640 + 10*(1 - k3), 'SII · LEY 21.133 · DESDE EL 01/01/2027', mixc(INK, PIEDRA, .18), PIEDRA, prog(t, T_OUT + 1.8, T_OUT + 2.3), 24, 24, 50)
        fit_text(d, (64, 1430 + 20*(1 - k3)), '¿Tu planilla ya', 56, PAPEL, k3, 'manrope', 700)
        fit_text(d, (64, 1498 + 20*(1 - k3)), 'calcula el 16%?', 56, PAPEL, k3, 'manrope', 700)
        fit_text(d, (64, 1640), 'Caso de ejemplo: Fer es un personaje.', 26, PIEDRA, k4, 'manrope', 500)
        fit_text(d, (64, 1700), 'Feliz 2027', 40, PAPEL, k4, 'manrope', 700)
        fit_text(d, (64, 1764), 'interforma.digital', 30, E, k4, 'mono')
    return img

# ---------- cuadro ----------
CX, CY, CSC = 475, 1545, 52       # calculadora
TX, TY, TSC = 900, 1905, 46       # mesa de Fer

def frame(t):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(surf)
    out = eout(prog(t, T_OUT, T_OUT + .6))
    background(ctx, t)
    ang = -.22 + .08*math.sin(t*.42)
    calculator(ctx, t, ang, CX, CY, CSC)
    # el gato sube a la calculadora y pisa una tecla
    gx, gy = N.project((1.3, 10.0, 0), ang, CX, CY, CSC)[:2]
    paw = math.sin(math.pi*prog(t, T_PAW - .25, T_PAW + .3))
    cat_at(ctx, gx, gy + 4, .6, prog(t, 2.5, 3.1), t, paw, -1)
    # Fer detrás de su mesa
    fer = 'surprised' if T_PCT < t < T_PCT + 1.0 else 'happy' if t > T_HAPPY else 'neutral'
    A.person(ctx, TX + 20, 1830, .55, 'fer', fer, t, arms_up=.6*math.sin(math.pi*prog(t, T_HAPPY, T_HAPPY + 1.0)))
    draw_items(ctx, table_items(-.15, TX, TY, TSC))
    # Punto
    if t > .8:
        u = prog(t, .8, 1.4)
        px = 165 + 8*math.sin(t*.7); py = 1730 + 480*(1 - eback(u))
        mood, look = 'atento', (.9, -.7)
        if 1.5 < t < 2.5: mood, look = 'saluda', (.6, -.3)
        if T_PCT - .1 < t < T_PCT + 1.2: mood, look = 'sorpresa', (1, -.6)
        if T_AMT - .3 < t < 10.9: mood, look = 'piensa', (.6, -.8)
        if 10.9 < t < 11.3: mood, look = 'atento', (.8, -1)
        if T_PAW + .1 < t < 13.9: mood, look = 'uy', (.9, -1)
        if 14.0 < t < T_CARDS[1]: mood, look = 'escucha', (1, -.3)
        if T_CARDS[1] < t < T_HAPPY: mood, look = 'trabaja', (.9, -.6)
        if t > T_HAPPY: mood = 'celebra'
        hop = 0
        if T_PCT < t < T_PCT + .6: hop = math.sin(math.pi*prog(t, T_PCT, T_PCT + .5))*1.2
        if t > T_HAPPY: hop = abs(math.sin((t - T_HAPPY)*6))*.8
        punto(ctx, px, py - 80*hop, 84, look, mood, t, blink_at(t), a_dots=prog(t, T_AMT - .2, T_AMT + .8))
    if out > 0:   # cierre en Umbra
        ctx.set_source_rgba(*INK, out); ctx.paint()
        mk = eout(prog(t, T_OUT + 1.0, T_OUT + 1.6))
        if mk > 0:
            calculator(ctx, 30, -.25 + .22*math.sin(t*.6), 330, 1340 - 40*(1 - mk), 38*(.6 + .4*mk), build=False, alpha=mk, state=('16%', 'RET. 2027'))
        if t > T_OUT + .3:
            k = eback(prog(t, T_OUT + .3, T_OUT + .9))
            pm = 'celebra' if t > T_OUT + 2.8 else 'saluda' if t > T_OUT + 1.6 else 'atento'
            hop = abs(math.sin((t - T_OUT - 2.8)*5))*.6 if t > T_OUT + 2.8 else 0
            punto(ctx, 850, 1190 + 300*(1 - k) - 70*hop, 118, (-.5, -.4), pm, t, blink_at(t, .4))
            cat_at(ctx, 640, 1330, .8, prog(t, T_OUT + .5, T_OUT + 1.0), t)
    arr = np.ndarray((H, W, 4), np.uint8, surf.get_data())[:, :, [2, 1, 0, 3]].copy()
    img = Image.fromarray(arr, 'RGBA'); img.alpha_composite(text_layer(t))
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
