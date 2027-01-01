"""Reel «El barrio de Punto · Ep. 06: Doña Rosa y el inventario del 31» en «píxeles 3D» (27 s, 1080×1920, 30 fps).
Interior de la ferretería de Doña Rosa a la hora del atardecer del 31 de diciembre (la ventana muestra cielo dorado,
cerros y casas de Viña en capas). Una estantería de vóxeles con cajas de cartón, latas de pintura y frascos de
tornillos; Doña Rosa cuenta en su cuaderno, el gato bota una caja, Punto piensa y «escanea» la estantería
(cada objeto queda con su visto). Tres ideas para que el stock se lleve solo todo el año. Cierre en Umbra con
la estantería en miniatura y el chip de la fuente (SII: inventarios al 31 de diciembre, regla general).
Punto según DESIGN.md §4 y src/lib/punto.ts (sin boca ni brazos, expresiones oficiales). El gato aparece en todo
el video. Caso de ejemplo: Doña Rosa es un personaje. Uso: python3 inventario_reel.py <salida> [t1,t2,...]"""
import math, os, sys, random
import numpy as np
import cairocffi as cairo
from PIL import Image, ImageDraw
_argv = sys.argv; sys.argv = [_argv[0], '/tmp/_nav_unused']
import navidad_reel as N
import anonuevo_reel as A
import leydatos_reel as LD
sys.argv = _argv

W, H, FPS, DUR = 1080, 1920, 30, 27.0
OUT = sys.argv[1] if len(sys.argv) > 1 else 'frames_inv'
hx, mixc, clamp, prog, eout, eback = N.hx, N.mixc, N.clamp, N.prog, N.eout, N.eback
INK, E, PAPEL, CIELO, E800, GOLD, SAGE, SAGE2 = N.INK, N.E, N.PAPEL, N.CIELO, N.E800, N.GOLD, N.SAGE, N.SAGE2
PIEDRA, PIEDRA_C, WOOD, WOOD_D = LD.PIEDRA, LD.PIEDRA_C, LD.WOOD, LD.WOOD_D
CARTON, CARTON_D, METAL = hx('#D2AE84'), hx('#B48D63'), hx('#D9D6D0')
font, rgba, chip, bubble, fit_text, wrap, draw_items, cat_at, punto, blink_at = (
    LD.font, LD.rgba, LD.chip, LD.bubble, LD.fit_text, LD.wrap, LD.draw_items, LD.cat_at, LD.punto, LD.blink_at)
rnd = random.Random(3112)

# ---------- tiempos ----------
T_PAW, T_FALL, T_LAND = 5.9, 6.15, 6.75       # el gato bota la caja de arriba
T_SCAN0, T_SCAN1 = 12.0, 14.2                 # Punto «escanea» la estantería
T_BACK = 11.9                                 # la caja vuelve a su lugar
T_CARDS = (15.3, 16.9, 18.5)
T_HAPPY = 19.5
T_OUT = 21.5

# ---------- caja con tamaño por eje (misma luz y proyección que cube_polys) ----------
def box_polys(c, s, col, ang, cx, cy, sc, sides_only=False):
    pts = [N.project((c[0] + u*s[0], c[1] + v*s[1], c[2] + w*s[2]), ang, cx, cy, sc) for (u, v, w) in N.CUBE]
    ca, sa = math.cos(ang), math.sin(ang); cp, sp = math.cos(math.radians(24)), math.sin(math.radians(24))
    polys = []
    for idx, n in N.FACES:
        if sides_only and n[1] != 0: continue
        nx, nz = n[0]*ca - n[2]*sa, n[0]*sa + n[2]*ca
        ny, nz2 = n[1]*cp - nz*sp, n[1]*sp + nz*cp
        if nz2 < 0: continue
        lum = .62 + .38*max(0, n[0]*N.LIGHT[0] + n[1]*N.LIGHT[1] + n[2]*N.LIGHT[2])
        polys.append(([(pts[i][0], pts[i][1]) for i in idx], tuple(min(1, x*lum) for x in col)))
    return sum(p[2] for p in pts)/8, polys

# ---------- estantería ----------
STRUCT = []    # [pos, col, t0, origen, giro, capa]   capa 0 = fondo (se pinta antes)
for j in range(10):
    for x in (-5, 4):
        STRUCT.append([(x, j, 0), WOOD_D if j % 2 else WOOD, 1])
for j in (0, 3, 6, 9):
    for x in range(-4, 4):
        STRUCT.append([(x, j, 0), mixc(WOOD, PAPEL, .25) if (x + j) % 2 else WOOD, 1])
for j in range(10):
    for x in range(-4, 4):
        if j in (0, 3, 6, 9): continue
        STRUCT.append([(x, j, -1), mixc(WOOD_D, INK, .25) if (x + j) % 2 else mixc(WOOD_D, INK, .32), 0])
for v in STRUCT:
    v += [.15 + v[0][1]/10*1.1 + rnd.random()*.45, (rnd.uniform(-12, 12), rnd.uniform(14, 24), rnd.uniform(-6, 6)), rnd.uniform(-3, 3)]

PAINT = [E, CIELO, SAGE2, GOLD, E800]
ITEMS = []     # (nombre, centro, tamaño, tipo, color, t_aparece)
for n, (x, w) in enumerate(((-3.0, 2.3), (-.3, 2.2), (2.25, 2.1))):
    h = (1.9, 1.6, 2.0)[n]
    ITEMS.append((f'caja{n}', (x, .5 + h/2, .05), (w, h, 1.4), 'caja', CARTON if n != 1 else mixc(CARTON, PAPEL, .2), 1.3 + n*.12))
for n, x in enumerate((-3.75, -2.25, -.75, .75, 2.25)):
    ITEMS.append((f'lata{n}', (x, 3.5 + .7, .1), (1.1, 1.4, 1.1), 'lata', PAINT[n], 1.6 + n*.08))
for n, x in enumerate((-3.6, -2.4, -1.2)):
    ITEMS.append((f'frasco{n}', (x, 6.5 + .65, .1), (.9, 1.3, .9), 'frasco', CIELO, 2.0 + n*.08))
ITEMS.append(('rollo', (.6, 6.5 + .55, .05), (1.6, 1.1, 1.1), 'caja', mixc(CARTON, PIEDRA, .5), 2.25))
ITEMS.append(('cinta', (2.5, 6.5 + .45, .1), (1.3, .9, 1.0), 'caja', CARTON_D, 2.35))
FALL_ITEM = ('cajita', (-3.3, 9.5 + .45, .05), (1.2, .9, 1.0), 'caja', CARTON, 2.5)
SCAN_ORDER = sorted(ITEMS + [FALL_ITEM], key=lambda it: it[1][0])

def item_parts(kind, c, s, col):
    """Partes de cada objeto en orden de pintado (cuerpo → detalles)."""
    x, y, z = c; w, h, d = s
    if kind == 'caja':
        return [(c, s, col, False),
                ((x, y + h/2 + .01, z), (w*.98, .03, .3), mixc(col, PAPEL, .45), False),      # cinta del cierre
                ((x - w*.18, y - h*.05, z + d/2 + .01), (w*.34, h*.3, .02), PAPEL, False)]      # etiqueta
    if kind == 'lata':
        return [(c, s, METAL, False),
                ((x, y - h*.08, z), (w*1.04, h*.5, d*1.04), col, True),                      # etiqueta con el color
                ((x, y + h/2 + .02, z), (w*.82, .05, d*.82), mixc(METAL, INK, .2), False),     # tapa
                ((x + w*.22, y + h*.3, z + d/2 + .03), (w*.16, h*.28, .03), col, False)]       # chorreado
    if kind == 'frasco':
        return [(c, s, mixc(CIELO, PAPEL, .35), False),
                ((x, y + h/2 + .09, z), (w*.9, .2, d*.9), E800, False)]                          # tapa
    return [(c, s, col, False)]

def fall_pos(t):
    """Trayectoria de la caja que bota el gato y que después vuelve a su lugar."""
    c0 = FALL_ITEM[1]; c1 = (-6.6, .45, 1.4)
    if t < T_FALL: return c0, 0.0
    if t < T_LAND:
        u = prog(t, T_FALL, T_LAND)
        return (c0[0] + (c1[0] - c0[0])*u, c0[1] + (c1[1] - c0[1])*u*u + 1.2*math.sin(math.pi*u)*(1 - u), c0[2] + (c1[2] - c0[2])*u), 4*u
    if t < T_BACK:
        b = prog(t, T_LAND, T_LAND + .35)
        return (c1[0], c1[1] + .6*math.sin(math.pi*b), c1[2]), 4 + .3*math.sin(math.pi*b)
    u = eout(prog(t, T_BACK, T_BACK + .7))
    return (c1[0] + (c0[0] - c1[0])*u, c1[1] + (c0[1] - c1[1])*u + 4*math.sin(math.pi*u), c1[2] + (c0[2] - c1[2])*u), 4*(1 - u)

def shelf(ctx, t, ang, cx, cy, sc, build=True, alpha=1.0, with_fall=True):
    """Dibuja la estantería; devuelve los puntos de pantalla (arriba al frente) de cada objeto para los vistos."""
    back, items = [], []
    for (pos, col, layer, t0, (ox, oy, oz), sp) in STRUCT:
        u = prog(t, t0, t0 + .9) if build else 1
        if u <= 0: continue
        e = eback(u)
        p = (ox + (pos[0] - ox)*e, oy + (pos[1] - oy)*e, oz + (pos[2] - oz)*e)
        cube = N.cube_polys(p, (.35 + .65*eout(u))*.99, mixc(PAPEL, col, eout(prog(t, t0 + .3, t0 + .9)) if build else 1), ang, cx, cy, sc, spin=sp*(1 - eout(u)))
        (back if layer == 0 else items).append(cube)
    tops = {}
    for it in ITEMS + ([FALL_ITEM] if with_fall else []):
        name, c, s, kind, col, t0 = it
        k = eback(prog(t, t0, t0 + .45)) if build else 1
        if k <= 0: continue
        spin = 0
        if name == 'cajita' and build: c, spin = fall_pos(t)
        s2 = tuple(v*k for v in s)
        c2 = (c[0], c[1] - s[1]/2 + s2[1]/2, c[2]) if spin == 0 else c
        polys, dep = [], None
        for (pc, ps, pcol, so) in item_parts(kind, c2, s2, col):
            if spin:   # la caja que cae gira entera como un cubo simple
                d0, pl = N.cube_polys(c2, s2[0], pcol, ang, cx, cy, sc, spin=spin); polys += pl; dep = d0; break
            d0, pl = box_polys(pc, ps, pcol, ang, cx, cy, sc, so); polys += pl
            if dep is None: dep = d0
        items.append((dep, polys))
        tops[name] = N.project((c2[0], c2[1] + s2[1]/2 + .5, c2[2] + s2[2]/2), ang, cx, cy, sc)[:2]
    draw_items(ctx, back, alpha); draw_items(ctx, items, alpha)
    # detalles que hacen reconocibles los objetos: asa de las latas y tornillos dentro de los frascos
    for it in ITEMS:
        name, (x, y, z), (w, h, d), kind, col, t0 = it
        k = prog(t, t0 + .3, t0 + .6) if build else 1
        if k <= 0: continue
        if kind == 'lata':
            P = lambda p: N.project(p, ang, cx, cy, sc)[:2]
            a0, a1 = P((x - w*.42, y + h/2 + .04, z)), P((x + w*.42, y + h/2 + .04, z))
            mid = P((x, y + h/2 + .55, z))
            ctx.set_source_rgba(*mixc(INK, PIEDRA, .25), alpha*k); ctx.set_line_width(max(1.5, sc*.06)); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.move_to(*a0); ctx.curve_to(a0[0], mid[1], a1[0], mid[1], *a1); ctx.stroke()
        elif kind == 'frasco':
            R = random.Random(name)
            for _ in range(9):
                px, py = N.project((x + R.uniform(-.32, .32)*w, y + R.uniform(-.42, .25)*h, z + d/2 + .02), ang, cx, cy, sc)[:2]
                ctx.set_source_rgba(*mixc(INK, PIEDRA, R.random()*.5), alpha*k)
                q = max(2, sc*.09); ctx.rectangle(round(px - q/2), round(py - q/2), q, q*.6 + 1); ctx.fill()
    return tops

def check_badge(ctx, x, y, k, r=17):
    if k <= 0: return
    r *= eback(k)
    ctx.set_source_rgba(*E, clamp(k)); ctx.arc(x, y, r, 0, 6.283); ctx.fill()
    ctx.set_source_rgba(*INK, clamp(k)); ctx.set_line_width(r*.22); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.move_to(x - r*.45, y + r*.02); ctx.line_to(x - r*.12, y + r*.35); ctx.line_to(x + r*.48, y - r*.32); ctx.stroke()

def scan_time(name):
    names = [it[0] for it in SCAN_ORDER]
    return T_SCAN0 + .25 + (T_SCAN1 - T_SCAN0 - .5)*names.index(name)/(len(names) - 1)

# ---------- fondo: ferretería al atardecer ----------
WIN = (636, 640, 1012, 1000)       # ventana x0, y0, x1, y1
FLOOR_Y = 1520
SKY_A, SKY_B = hx('#F3C98A'), hx('#F6E7CF')
SKY_C, SKY_D = hx('#EBA27A'), hx('#F3D3B4')
FAR, MID = mixc(hx('#C9A9A0'), PIEDRA, .4), mixc(SAGE, WOOD, .35)
HOUSES = [(n*44 + rnd.uniform(-8, 8), rnd.choice([30, 36, 42]), rnd.choice([26, 32, 40]), LD.HOUSE_COLS[n % 6], rnd.random()) for n in range(12)]

def outside(ctx, t):
    x0, y0, x1, y1 = WIN
    ctx.save(); ctx.rectangle(x0, y0, x1 - x0, y1 - y0); ctx.clip()
    dusk = prog(t, 0, T_OUT)
    g = cairo.LinearGradient(0, y0, 0, y1)
    g.add_color_stop_rgb(0, *mixc(SKY_A, SKY_C, dusk)); g.add_color_stop_rgb(1, *mixc(SKY_B, SKY_D, dusk)); ctx.set_source(g); ctx.paint()
    sx, sy = 900, 880 + 50*dusk
    glow = cairo.RadialGradient(sx, sy, 0, sx, sy, 200); glow.add_color_stop_rgba(0, *GOLD, .55); glow.add_color_stop_rgba(1, *GOLD, 0)
    ctx.set_source(glow); ctx.paint(); N.pix_disc(ctx, sx, sy, 46, mixc(GOLD, E, .25 + .35*dusk), 1, 10)
    for (base, amp, col, f1, ph, sp) in ((900, 70, FAR, .012, .5, 3), (950, 80, MID, .018, 2.0, 7)):
        ctx.set_source_rgb(*col); ctx.move_to(x0, y1)
        for x in range(x0, x1 + 12, 12): ctx.line_to(x, round((base - amp*(.6 + .4*math.sin((x + t*sp)*f1 + ph)))/4)*4)
        ctx.line_to(x1, y1); ctx.close_path(); ctx.fill()
    for (hx0, w, h, col, r) in HOUSES:
        x = x0 + (hx0 + t*7) % (x1 - x0 + 80) - 40
        yb = 950 - 80*(.6 + .4*math.sin((x + t*7)*.018 + 2.0)) + 18
        X, Y = round((x - w/2)/4)*4, round((yb - h)/4)*4
        ctx.set_source_rgb(*col); ctx.rectangle(X, Y, w, h); ctx.fill()
        ctx.set_source_rgb(*mixc(E800, PIEDRA, .35)); ctx.move_to(X - 4, Y); ctx.line_to(X + w/2, Y - 12); ctx.line_to(X + w + 4, Y); ctx.close_path(); ctx.fill()
        ctx.set_source_rgba(*GOLD, .9 if r > .4 else .5); ctx.rectangle(X + 7, Y + 9, 8, 8); ctx.fill()
    ctx.restore()
    # marco y travesaños
    ctx.set_source_rgb(*WOOD_D); ctx.set_line_width(16); ctx.rectangle(x0, y0, x1 - x0, y1 - y0); ctx.stroke()
    ctx.set_line_width(10); ctx.move_to((x0 + x1)/2, y0); ctx.line_to((x0 + x1)/2, y1); ctx.move_to(x0, (y0 + y1)/2 - 40); ctx.line_to(x1, (y0 + y1)/2 - 40); ctx.stroke()
    ctx.set_source_rgb(*WOOD); ctx.rectangle(x0 - 26, y1 + 4, x1 - x0 + 52, 20); ctx.fill()

def pegboard(ctx):
    x0, y0, x1, y1 = 64, 660, 540, 1000
    ctx.set_source_rgb(*mixc(CARTON, PAPEL, .3)); ctx.rectangle(x0, y0, x1 - x0, y1 - y0); ctx.fill()
    ctx.set_source_rgba(*INK, .18)
    for x in range(x0 + 20, x1, 28):
        for y in range(y0 + 20, y1, 28): ctx.rectangle(x - 2, y - 2, 5, 5)
    ctx.fill()
    ctx.set_source_rgb(*WOOD_D); ctx.set_line_width(8); ctx.rectangle(x0, y0, x1 - x0, y1 - y0); ctx.stroke()
    # martillo
    ctx.set_source_rgb(*WOOD); ctx.rectangle(118, 730, 22, 210); ctx.fill()
    ctx.set_source_rgb(*mixc(INK, PIEDRA, .3)); ctx.rectangle(82, 712, 96, 40); ctx.fill(); ctx.rectangle(164, 712, 26, 22); ctx.fill()
    # llave inglesa
    ctx.set_source_rgb(*mixc(METAL, INK, .25)); ctx.rectangle(242, 740, 24, 190); ctx.fill()
    ctx.arc(254, 728, 34, 0, 6.283); ctx.fill(); ctx.set_source_rgb(*mixc(CARTON, PAPEL, .3)); ctx.rectangle(244, 690, 20, 42); ctx.fill()
    # serrucho
    ctx.set_source_rgb(*mixc(METAL, INK, .12)); ctx.move_to(330, 720); ctx.line_to(480, 720); ctx.line_to(480, 760); ctx.line_to(330, 800); ctx.close_path(); ctx.fill()
    ctx.set_source_rgb(*mixc(METAL, INK, .35))
    for x in range(334, 480, 12): ctx.move_to(x, 800 - (x - 330)*40/150); ctx.line_to(x + 6, 806 - (x - 330)*40/150); ctx.line_to(x + 12, 800 - (x + 12 - 330)*40/150); ctx.fill()
    ctx.set_source_rgb(*E800); ctx.rectangle(480, 712, 40, 56); ctx.fill()
    # rollo de cinta métrica
    ctx.set_source_rgb(*GOLD); ctx.rectangle(330, 850, 80, 80); ctx.fill(); ctx.set_source_rgb(*INK); ctx.rectangle(354, 874, 32, 32); ctx.fill()
    ctx.set_source_rgb(*GOLD); ctx.rectangle(410, 900, 90, 12); ctx.fill()

def background(ctx, t):
    g = cairo.LinearGradient(0, 0, 0, FLOOR_Y); g.add_color_stop_rgb(0, *mixc(PIEDRA_C, PAPEL, .4)); g.add_color_stop_rgb(1, *PIEDRA_C)
    ctx.set_source(g); ctx.rectangle(0, 0, W, FLOOR_Y); ctx.fill()
    ctx.set_source_rgba(*PIEDRA, .25)
    for x in range(0, W, 90): ctx.rectangle(x, 0, 3, FLOOR_Y)
    ctx.fill()
    outside(ctx, t); pegboard(ctx)
    # zócalo
    ctx.set_source_rgb(*mixc(WOOD, PAPEL, .4)); ctx.rectangle(0, 1380, W, FLOOR_Y - 1380); ctx.fill()
    ctx.set_source_rgba(*WOOD_D, .5)
    for x in range(0, W, 60): ctx.rectangle(x, 1380, 3, FLOOR_Y - 1380)
    ctx.fill(); ctx.set_source_rgb(*WOOD_D); ctx.rectangle(0, 1372, W, 10); ctx.fill()
    # piso de tablas en perspectiva
    ctx.set_source_rgb(*mixc(WOOD, WOOD_D, .3)); ctx.rectangle(0, FLOOR_Y, W, H - FLOOR_Y); ctx.fill()
    ctx.set_source_rgba(*WOOD_D, .8); ctx.set_line_width(3)
    for n in range(-8, 9):
        ctx.move_to(540 + n*70, FLOOR_Y); ctx.line_to(540 + n*230, H); ctx.stroke()
    for y in (1560, 1620, 1700, 1800): ctx.move_to(0, y); ctx.line_to(W, y); ctx.stroke()
    ctx.set_source_rgb(*WOOD_D); ctx.rectangle(0, FLOOR_Y - 4, W, 8); ctx.fill()
    # luz de la tarde que entra por la ventana
    x0, y0, x1, y1 = WIN; k = .10 + .06*prog(t, 0, T_OUT)
    ctx.set_source_rgba(*GOLD, k); ctx.move_to(x0, y1); ctx.line_to(x1, y1); ctx.line_to(x1 - 120, H); ctx.line_to(x0 - 420, H); ctx.close_path(); ctx.fill()

# ---------- cuaderno de Doña Rosa ----------
def notebook(ctx, x, y, t, k):
    if k <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.rotate(-.08)
    ctx.set_source_rgba(*PAPEL, k); ctx.rectangle(-80, -46, 160, 92); ctx.fill()
    ctx.set_source_rgba(*INK, k); ctx.set_line_width(3); ctx.rectangle(-80, -46, 160, 92); ctx.stroke()
    ctx.move_to(0, -46); ctx.line_to(0, 46); ctx.stroke()
    ctx.set_source_rgba(*CIELO, k); ctx.set_line_width(2)
    for yy in range(-30, 44, 14): ctx.move_to(-74, yy); ctx.line_to(74, yy); ctx.stroke()
    n = int(min(18, 3 + max(0, t - .5)*2.6)) if t < T_CARDS[0] else 18
    ctx.set_source_rgba(*INK, k); ctx.set_line_width(3)
    for i in range(n):
        g, j = divmod(i, 5); col, row = g % 2, g // 2
        bx, by = -70 + col*80 + (j if j < 4 else 0)*9, -34 + row*28
        if j < 4: ctx.move_to(bx, by); ctx.line_to(bx + 2, by + 18)
        else: ctx.move_to(bx - 4, by + 14); ctx.line_to(bx + 34, by + 2)
        ctx.stroke()
    ctx.restore()
    # lápiz
    ctx.set_source_rgba(*GOLD, k); ctx.set_line_width(10); ctx.set_line_cap(cairo.LINE_CAP_BUTT)
    wob = 6*math.sin(t*9) if t < 6.6 else 0
    ctx.move_to(x + 70 + wob, y - 64); ctx.line_to(x + 22 + wob, y - 6); ctx.stroke()
    ctx.set_source_rgba(*INK, k); ctx.set_line_width(5); ctx.move_to(x + 26 + wob, y - 11); ctx.line_to(x + 18 + wob, y - 1); ctx.stroke()

# ---------- textos ----------
PH = [(.3, 3.3, [('Hoy es 31.', 'E'), ('Doña Rosa no brinda:', 'L'), ('está contando.', 'L')]),
      (3.5, 7.4, [('Caja por caja,', 'L'), ('lata por lata,', 'L'), ('en un cuaderno.', 'E')]),
      (7.6, 11.6, [('Por regla general,', 'L'), ('el inventario se hace', 'L'), ('al 31 de diciembre.', 'E')]),
      (11.8, 14.6, [('¿Y si el stock', 'L'), ('se llevara solo', 'E'), ('todo el año?', 'E')]),
      (14.8, T_OUT - .1, [('Así lo lleva Punto:', 'L')])]
CARDS = [('1', 'Cada venta descuenta', 'El stock baja solo cuando vendes.'),
         ('2', 'Aviso antes de que falte', 'Te escribe cuando quedan pocas.'),
         ('3', 'El 31, solo confirmas', 'Cuentas para revisar, no desde cero.')]

def led_chip(d, x, y, s, a, t):
    if a <= 0: return
    f = font('mono', 26); w = d.textlength(s, font=f) + 92; h = 56
    d.rounded_rectangle((x, y, x + w, y + h), h//2, fill=rgba(INK, a))
    on = .6 + .4*math.sin(t*5)
    d.ellipse((x + 24, y + 19, x + 42, y + 37), fill=rgba(mixc(SAGE2, PAPEL, .2), a*on))
    d.text((x + 58, y + 12), s, font=f, fill=rgba(PAPEL, a))

def text_layer(t):
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    chip(d, 64, 100, 'EL BARRIO DE PUNTO · EP. 06', E, INK, prog(t, .2, .6))
    if t < T_OUT:
        for a0, b0, lines in PH:
            for i, (s, c) in enumerate(lines):
                k = min(eout(prog(t, a0 + i*.12, a0 + i*.12 + .4)), 1 - prog(t, b0 - .25, b0))
                if k <= 0: continue
                fit_text(d, (64, 230 + i*100 + 18*(1 - k)), s, 88, E800 if c == 'E' else INK, k)
        k = min(eout(prog(t, 8.2, 8.6)), 1 - prog(t, 11.3, 11.6))
        chip(d, 64, 560, 'SII · INVENTARIOS AL 31 DE DICIEMBRE', INK, PAPEL, k, 24, 24, 52)
        for n, (num, title, body) in enumerate(CARDS):
            k = eout(prog(t, T_CARDS[n], T_CARDS[n] + .45))
            if k <= 0: continue
            x0, y0 = 64 + 70*(1 - k), 360 + n*172
            cur = n == 2 or t < T_CARDS[n + 1]
            d.rounded_rectangle((x0, y0, x0 + 952, y0 + 152), 26, fill=rgba(PAPEL, k*.97), outline=rgba(E if cur else PIEDRA, k), width=5 if cur else 3)
            d.rounded_rectangle((x0 + 26, y0 + 26, x0 + 126, y0 + 126), 18, fill=rgba(E, k))
            fn = font('outfit', 70); bw = d.textlength(num, font=fn)
            d.text((x0 + 76 - bw/2, y0 + 30), num, font=fn, fill=rgba(INK, k))
            d.text((x0 + 152, y0 + 22), title, font=font('outfit', 48), fill=rgba(INK, k))
            d.text((x0 + 152, y0 + 88), body, font=font('manrope', 32, 500), fill=rgba(INK, k))
        led_chip(d, 652, 900, 'STOCK AL DÍA', min(eout(prog(t, T_CARDS[0] + .2, T_CARDS[0] + .6)), 1 - prog(t, T_OUT - .3, T_OUT)), t)
        k1 = min(eout(prog(t, 4.1, 4.4)), 1 - prog(t, 5.9, 6.2))
        bubble(d, 560, 1372, 460, '¿Eran 340 o 430?', k1, 900)
        k2 = min(eout(prog(t, T_HAPPY, T_HAPPY + .3)), 1 - prog(t, T_OUT - .3, T_OUT))
        bubble(d, 560, 1372, 460, '¡Llego a la cena!', k2, 900)
    else:
        k1, k2, k3, k4 = [eout(prog(t, T_OUT + x, T_OUT + x + .5)) for x in (.4, 1.0, 2.0, 2.8)]
        fit_text(d, (64, 250 + 20*(1 - k1)), 'Que el 2027', 104, PAPEL, k1)
        fit_text(d, (64, 390 + 20*(1 - k2)), 'no te pille', 84, E, k2)
        fit_text(d, (64, 486 + 20*(1 - k2)), 'contando cajas.', 84, E, k2)
        chip(d, 118, 850 + 10*(1 - k3), 'SII · INVENTARIOS AL 31/12', mixc(INK, PIEDRA, .18), PIEDRA, prog(t, T_OUT + 1.8, T_OUT + 2.3), 24, 24, 50)
        fit_text(d, (64, 1430 + 20*(1 - k3)), '¿Cómo llevas hoy', 56, PAPEL, k3, 'manrope', 700)
        fit_text(d, (64, 1498 + 20*(1 - k3)), 'el stock de tu negocio?', 56, PAPEL, k3, 'manrope', 700)
        fit_text(d, (64, 1640), 'Caso de ejemplo: Doña Rosa es un personaje.', 26, PIEDRA, k4, 'manrope', 500)
        fit_text(d, (64, 1700), 'Feliz cierre de año', 40, PAPEL, k4, 'manrope', 700)
        fit_text(d, (64, 1764), 'interforma.digital', 30, E, k4, 'mono')
    return img

# ---------- cuadro ----------
SX, SY, SSC = 520, 1540, 56          # estantería
MX, MY, MSC = 800, 1890, 44          # mostrador

def frame(t):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(surf)
    out = eout(prog(t, T_OUT, T_OUT + .6))
    background(ctx, t)
    ang = -.2 + .07*math.sin(t*.45)
    tops = shelf(ctx, t, ang, SX, SY, SSC)
    # barrido de Punto sobre la estantería
    if T_SCAN0 < t < T_SCAN1 + .3:
        u = prog(t, T_SCAN0, T_SCAN1)
        x = SX - 5.8*SSC + 11.6*SSC*u; a = min(1, 4*u, 4*(1 - u) + .2)*(1 - prog(t, T_SCAN1, T_SCAN1 + .3))
        for w, al in ((60, .14), (24, .28)):
            ctx.set_source_rgba(*E, al*a); ctx.rectangle(round((x - w/2)/6)*6, 1010, w, 560); ctx.fill()
    if t > T_SCAN0:
        for name, (bx, by) in tops.items():
            check_badge(ctx, bx, by, prog(t, scan_time(name), scan_time(name) + .3))
    # el gato arriba de la estantería (bota la caja)
    gx, gy = N.project((.6, 9.5, 0), ang, SX, SY, SSC)[:2]
    paw = math.sin(math.pi*prog(t, T_PAW, T_PAW + .45))
    cat_at(ctx, gx, gy + 4, .62, prog(t, 1.9, 2.5), t, paw, -1)
    # Doña Rosa detrás del mostrador
    rose = 'surprised' if T_LAND - .05 < t < T_LAND + .9 else 'happy' if t > T_HAPPY else 'neutral'
    A.person(ctx, MX + 70, 1795, .6, 'rosa', rose, t, arms_up=.6*math.sin(math.pi*prog(t, T_HAPPY, T_HAPPY + 1.0)))
    draw_items(ctx, LD.counter_items(-.12, MX, MY, MSC))
    notebook(ctx, MX - 90, 1752, t, 1.0)
    # Punto
    if t > .8:
        u = prog(t, .8, 1.4)
        px = 190 + 10*math.sin(t*.7); py = 1720 + 480*(1 - eback(u))
        mood, look = 'atento', (.9, -.8)
        if 1.7 < t < 2.6: mood, look = 'sorpresa', (1, -.4)
        if 3.5 < t < T_LAND - .05: mood, look = 'uy', (.9, -.5)
        if T_LAND - .05 < t < 7.5: mood, look = 'sorpresa', (.2, -1)
        if 7.6 < t < 11.7: mood, look = 'piensa', (.5, -.8)
        if 11.7 < t < 14.6: mood, look = 'trabaja', (.9, -.7)
        if 14.6 < t < T_CARDS[1] + .8: mood, look = 'escucha', (1, -.3)
        if T_CARDS[1] + .8 < t < T_HAPPY: mood, look = 'atento', (.9, -.7)
        if t > T_HAPPY: mood = 'celebra'
        hop = 0
        if T_LAND < t < T_LAND + .7: hop = math.sin(math.pi*prog(t, T_LAND, T_LAND + .5))*1.3
        if t > T_HAPPY: hop = abs(math.sin((t - T_HAPPY)*6))*.8
        punto(ctx, px, py - 80*hop, 88, look, mood, t, blink_at(t), a_dots=prog(t, 7.8, 8.8))
    if out > 0:   # cierre en Umbra
        ctx.set_source_rgba(*INK, out); ctx.paint()
        mk = eout(prog(t, T_OUT + 1.0, T_OUT + 1.6))
        if mk > 0:
            mtops = shelf(ctx, 30, -.25 + .25*math.sin(t*.6), 330, 1330 - 40*(1 - mk), 36*(.6 + .4*mk), build=False, alpha=mk)
            for n, (name, (bx, by)) in enumerate(sorted(mtops.items(), key=lambda kv: kv[1][0])):
                check_badge(ctx, bx, by, prog(t, T_OUT + 1.6 + n*.06, T_OUT + 1.9 + n*.06)*mk, 11)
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
