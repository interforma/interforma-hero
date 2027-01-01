"""Reel de Punto para el Día de los Inocentes (28/12) en «píxeles 3D» (26 s, 1080×1920, 30 fps).
Un teléfono de vóxeles responde solo los WhatsApp; el gato bota un cubo, todo se desarma («¿Inocente?»),
Punto lo vuelve a armar: no es broma, un agente de IA sí responde precios, horarios y agenda.
Punto según DESIGN.md §4 (sin boca, expresiones oficiales). Uso: python3 inocentes_reel.py <salida> [t1,t2]"""
import math, os, sys, random
import numpy as np
import cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont
_argv = sys.argv; sys.argv = [_argv[0], '/tmp/_nav_unused']
import navidad_reel as N
sys.argv = _argv

W, H, FPS, DUR = 1080, 1920, 30, 26.0
OUT = sys.argv[1] if len(sys.argv) > 1 else 'frames_in'
os.makedirs(OUT, exist_ok=True)
hx, mixc, clamp, prog, eout, eback = N.hx, N.mixc, N.clamp, N.prog, N.eout, N.eback
INK, E, PAPEL, CIELO, E800, GOLD, SAGE, SAGE2 = N.INK, N.E, N.PAPEL, N.CIELO, N.E800, N.GOLD, N.SAGE, N.SAGE2
PIEDRA, PIEDRA_C, GRIS = hx('#BEB8AE'), hx('#E4E3DF'), hx('#5C564E')
rnd = random.Random(2812)

T_CAT, T_FALL, T_REB, T_OUT = 8.2, 8.7, 12.4, 21.0

# ---------- teléfono de vóxeles: cubos de media unidad, 13×27 ----------
PH = []
HEAD = mixc(INK, PIEDRA, .25); CHAT = mixc(CIELO, PIEDRA_C, .35)
def phone_cell(c, r):
    """Color de cada celda del teléfono, o None si va vacía (esquinas redondeadas)."""
    if (c in (0, 12) and r in (0, 1, 25, 26)) or (c in (1, 11) and r in (0, 26)): return None
    if c in (0, 12) or r in (0, 26) or (c in (1, 11) and r in (1, 25)): return INK          # marco delgado
    if r == 25: return INK if 5 <= c <= 7 else HEAD                                           # isla de la cámara
    if 22 <= r <= 24:                                                                          # encabezado del chat
        if c == 2 and r == 23: return E                                                        # foto del contacto
        if 4 <= c <= 7 and r == 23: return PAPEL                                               # nombre
        if 4 <= c <= 5 and r == 22: return PIEDRA                                              # «en línea»
        return HEAD
    if r == 1: return INK if 4 <= c <= 8 else CHAT                                             # barra de inicio
    if r == 2:                                                                                 # caja para escribir
        if c == 10: return E                                                                   # botón enviar
        return PAPEL if 1 <= c <= 9 else CHAT
    return CHAT
for c in range(13):
    for r in range(27):
        col = phone_cell(c, r)
        if col is None: continue
        PH.append([(c - 6)*.5, r*.5 + .25, col, 'marco' if col == INK else 'pantalla',
                   (rnd.uniform(-1, 1), rnd.uniform(.2, 1.4), rnd.uniform(-.6, .9)), rnd.uniform(-4, 4), rnd.random()*.3])
for r in (17, 18, 20):   # botones laterales
    PH.append([3.5, r*.5 + .25, INK, 'marco', (rnd.uniform(0, 1), rnd.uniform(.2, 1.4), rnd.uniform(-.6, .9)), rnd.uniform(-4, 4), rnd.random()*.3])
# burbujas: (fila, ancho, lado, t_aparece)  lado -1 = cliente (Papel, izquierda), 1 = respuesta (Energía, derecha)
BUB = [(10.4, 3, -1, 3.6), (9.2, 3, 1, 4.3), (8.0, 4, -1, 5.0), (6.8, 3, 1, 5.6), (5.6, 2, -1, 6.3), (4.4, 4, 1, 6.9),
       (3.2, 3, -1, 7.4), (2.0, 3, 1, 7.9)]
BUB2 = [(10.4, 4, -1, 13.6), (9.2, 3, 1, 14.1), (8.0, 3, -1, 14.7), (6.8, 4, 1, 15.2), (5.6, 3, -1, 15.8), (4.4, 3, 1, 16.3),
        (3.2, 2, -1, 16.9), (2.0, 4, 1, 17.4)]
DUST = [(rnd.random()*W, rnd.random()*H, rnd.random(), rnd.random()*6.28, rnd.randrange(4)) for _ in range(160)]
DCOL = [E, CIELO, PIEDRA, GOLD]

def sky(ctx, t):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *PAPEL); g.add_color_stop_rgb(.7, *PIEDRA_C); g.add_color_stop_rgb(1, *mixc(PIEDRA_C, PIEDRA, .5))
    ctx.set_source(g); ctx.paint()
    # cuadrícula de píxeles muy suave
    ctx.set_source_rgba(*PIEDRA, .18)
    for x in range(0, W, 60): ctx.rectangle(x, 0, 2, H)
    for y in range(0, H, 60): ctx.rectangle(0, y, W, 2)
    ctx.fill()

def dust(ctx, t, lo, hi):
    for (x0, y0, z, ph, c) in DUST:
        if not (lo <= z < hi): continue
        s = 4 + 10*z; y = (y0 - (30 + 80*z)*t) % (H + 40) - 20; x = x0 + 30*math.sin(t*.8 + ph)
        ctx.set_source_rgba(*DCOL[c], .25 + .45*z); ctx.rectangle(round(x/4)*4, round(y/4)*4, s, s); ctx.fill()

def draw_items(ctx, items):
    items.sort(key=lambda it: it[0]); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    for _, polys in items:
        for pts, col in polys:
            ctx.move_to(*pts[0])
            for p in pts[1:]: ctx.line_to(*p)
            ctx.close_path(); ctx.set_source_rgb(*col); ctx.fill_preserve(); ctx.set_source_rgba(*INK, .3); ctx.set_line_width(1.2); ctx.stroke()

def scatter(t):
    """0 = armado, 1 = desarmado (cae tras el golpe del gato, se rearma con Punto)."""
    return eout(prog(t, T_FALL, T_FALL + .9)) * (1 - eback(prog(t, T_REB, T_REB + 1.1)))

def phone_items(t, ang, cx, cy, sc):
    items = []; s = scatter(t)
    build = prog(t, .3, 2.0)
    for (i, j, col, kind, (vx, vy, vz), sp, dl) in PH:
        u = prog(t, .3 + dl + j*.035, .9 + dl + j*.035)
        if u <= 0: continue
        e = eback(u)
        pos = [i, j + 14*(1 - e), 0]
        k = clamp(s*1.15 - dl)
        if k > 0:
            pos = [i + vx*7*k, j + (vy*5 - 13.5 - j*.4)*k + 4*math.sin(math.pi*k)*vy, vz*6*k]
        jit = 0
        if T_FALL - .5 < t < T_FALL: jit = .08*math.sin(t*70 + i + j)
        items.append(N.cube_polys((pos[0] + jit, pos[1], pos[2]), .49*(.4 + .6*eout(u)), col, ang, cx, cy, sc, spin=sp*k + (1-eout(u))*sp*.5))
    # burbujas: barras de cubos que salen de la pantalla
    for lst in (BUB, BUB2):
        for (row, w, side, t0) in lst:
            u = prog(t, t0, t0 + .35)
            if u <= 0: continue
            if lst is BUB and t > T_FALL - .1: continue
            if lst is BUB2 and t < T_REB: continue
            e = eback(u)
            col = PAPEL if side < 0 else E
            y = 1.75 + (row - 2.0)/8.4*8.4
            for n in range(w + 1):
                x = (-2.5 + n*.5) if side < 0 else (2.5 - n*.5)
                for dy in (0, .45):
                    items.append(N.cube_polys((x, y + dy, .3 + .2*e), .45*e, col, ang, cx, cy, sc))
            if side > 0 and u >= 1:   # check de enviado
                items.append(N.cube_polys((2.5 - (w + 1)*.5, y, .45), .3, SAGE2 if t > t0 + .5 else PIEDRA, ang, cx, cy, sc))
    # cubo que bota el gato (arriba a la derecha del teléfono)
    kk = prog(t, T_CAT + .25, T_FALL + .4)
    if t < T_REB + .3:
        cpos = (2.4 + 3*kk, 14.1 + 2*math.sin(math.pi*kk) - 16*kk*kk, 0) if kk > 0 else (2.4, 14.1, 0)
        if prog(t, 1.6, 2.2) > 0: items.append(N.cube_polys(cpos, .9*eout(prog(t, 1.6, 2.2)), GOLD, ang, cx, cy, sc, spin=5*kk))
    return items

def cat_on_phone(ctx, t, ang, cx, cy, sc):
    # el gato se asoma arriba del teléfono y bota el cubo dorado
    k = prog(t, 6.6, 7.2) * (1 - prog(t, T_FALL - .2, T_FALL + .2))
    k2 = prog(t, T_REB + 1.6, T_REB + 2.2)
    if k > 0:
        x, y, _ = N.project((.9, 13.4, 0), ang, cx, cy, sc)
        paw = math.sin(math.pi*prog(t, T_CAT, T_CAT + .5))
        ctx.save(); ctx.translate(x, y - 20*eback(k) + 40); ctx.scale(.7, .7)
        if paw > 0:
            ctx.set_source_rgb(*hx('#7B7068')); ctx.set_line_width(22); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.move_to(40, -60); ctx.line_to(40 + 120*paw, -70 - 40*paw); ctx.stroke()
        N.cat_full(ctx, 0, 0, 1, t); ctx.restore()
    if k2 > 0:  # después se sienta en el piso, a la derecha
        x, y, _ = N.project((5.6, 0, 1.5), ang, cx, cy, sc)
        ctx.save(); ctx.translate(x, y); ctx.scale(.78, .78); N.cat_full(ctx, 0, 0, eout(k2), t); ctx.restore()

def label_lines(d, t):
    P = [(.3, 3.4, [('28 de diciembre:', 'L'), ('Día de los Inocentes.', 'E')]),
         (3.6, 7.9, [('Noticia: desde hoy', 'L'), ('tu WhatsApp', 'L'), ('se responde solo.', 'E')]),
         (9.0, 12.2, [('…¿Inocente?', 'E')]),
         (12.6, 16.6, [('No es broma.', 'L'), ('Un agente de IA', 'E'), ('sí responde solo.', 'E')]),
         (16.8, 20.8, [('Precios, horarios', 'L'), ('y agenda, también', 'L'), ('a las 23:00.', 'E')])]
    for a0, b0, lines in P:
        for i, (s, c) in enumerate(lines):
            k = min(eout(prog(t, a0 + i*.12, a0 + i*.12 + .4)), 1 - prog(t, b0 - .25, b0))
            if k <= 0: continue
            sz = 120 if s.startswith('…') else 88
            jx = 6*math.sin(t*50) if (s.startswith('…') and t < 10.2) else 0
            N.label(d, (64 + jx, 230 + i*100 + 18*(1-k)), s, sz, E if c == 'E' else INK, k)

def text_layer(t, out):
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    a = prog(t, .2, .6)
    mono = ImageFont.truetype(f'{N.FONTS}/jetbrains-mono-latin-400-normal.ttf', 30)
    lab = 'PUNTO EN ACCIÓN · INOCENTES'
    w = d.textlength(lab, font=mono) + 64
    d.rounded_rectangle((64, 100, 64+w, 164), 32, fill=(238, 110, 67, int(255*a)))
    d.text((96, 113), lab, font=mono, fill=(40, 31, 24, int(255*a)))
    if t < T_OUT: label_lines(d, t)
    else:
        k1, k2, k3, k4 = [eout(prog(t, T_OUT + x, T_OUT + x + .5)) for x in (.4, 1.0, 1.8, 2.4)]
        N.label(d, (64, 250 + 20*(1-k1)), 'La única', 104, PAPEL, k1)
        N.label(d, (64, 366 + 20*(1-k1)), 'inocentada:', 104, PAPEL, k1)
        N.label(d, (64, 500 + 20*(1-k2)), 'seguir respondiendo', 72, E, k2)
        N.label(d, (64, 584 + 20*(1-k2)), 'todo a mano.', 72, E, k2)
        N.label(d, (64, 1440 + 20*(1-k3)), '¿Cuántos mensajes', 56, PAPEL, k3, 'manrope', 700)
        N.label(d, (64, 1508 + 20*(1-k3)), 'respondiste tú este año?', 56, PAPEL, k3, 'manrope', 700)
        N.label(d, (64, 1700), 'Escríbenos y prueba el agente', 40, PAPEL, k4, 'manrope', 700)
        N.label(d, (64, 1764), 'interforma.digital', 30, E, k4, 'mono')
    return img

def frame(t):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(surf)
    sky(ctx, t)
    out = eout(prog(t, T_OUT, T_OUT + .6))
    dust(ctx, t, 0, .5)
    ang = .42*math.sin(t*.55) + .1
    cx, cy, sc = 540, 1560 - 120*out, 64*(1 - .25*out)
    # base de vóxeles
    base = []
    for i in range(-6, 7):
        for k in range(-3, 4):
            if i*i/40 + k*k/12 > 1: continue
            base.append(N.cube_polys((i, -.5, k), 1, PIEDRA_C if (i + k) % 2 else mixc(PIEDRA_C, PIEDRA, .5), ang, cx, cy, sc))
    draw_items(ctx, base)
    draw_items(ctx, phone_items(t, ang, cx, cy, sc))
    cat_on_phone(ctx, t, ang, cx, cy, sc)
    # chispa al rearmar
    if T_REB < t < T_REB + 1.4:
        k = prog(t, T_REB, T_REB + 1.4); sx, sy, _ = N.project((0, 6, 0), ang, cx, cy, sc)
        for n in range(26):
            a_ = n/26*6.283; r = 60 + 420*eout(k)
            ctx.set_source_rgba(*(E if n % 2 else GOLD), 1 - k); ctx.rectangle(round((sx + math.cos(a_)*r)/6)*6, round((sy + math.sin(a_)*r)/6)*6, 14*(1-k) + 4, 14*(1-k) + 4); ctx.fill()
    # Punto
    if t > 1.0:
        u = prog(t, 1.0, 1.6)
        px = 230 + 40*math.sin(t*.6); py = 1650 - 120*out + 500*(1 - eback(u))
        mood, look = 'atento', (.8, -.5)
        if 3.6 < t < T_FALL - .4: mood = 'trabaja' if int(t*2) % 3 else 'atento'
        if T_CAT < t < T_FALL: mood = 'sorpresa'; look = (.9, -1)
        if T_FALL < t < T_REB - 1.4: mood = 'uy'
        if T_REB - 1.4 < t < T_REB: mood = 'piensa'
        if T_REB < t < T_REB + 1.3: mood = 'sorpresa'
        if T_REB + 1.3 < t < 14.6 or 18.0 < t < 20.4: mood = 'celebra'
        if t > T_OUT + .5: mood = 'atento'; look = (.5, -.8)
        hop = abs(math.sin((t - T_REB)*5)) if T_REB + 1.3 < t < 14.6 else 0
        if T_REB - 1.0 < t < T_REB:  # corre hacia el teléfono a rearmarlo
            px += 120*math.sin(math.pi*prog(t, T_REB - 1.0, T_REB))
        N.punto2(ctx, px, py - 70*hop, 92, look, 'atento' if mood == 'trabaja' else mood,
                 .15 if 2.0 < (t % 2.3) < 2.08 else 1, t)
        if mood == 'trabaja':   # ojos «trabaja»: dos líneas horizontales (DESIGN.md)
            f = 92/72; X = lambda u_: px + (u_-100)*f + look[0]*92*.08; Y = lambda v: py - 70*hop + (v-108)*f + look[1]*92*.08
            ctx.set_source_rgb(*N.E); ctx.arc(px, py - 70*hop, 92, 0, 6.283); ctx.fill()
            ctx.set_source_rgb(*INK); ctx.set_line_width(8*f); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            for (a_, b_) in ((74, 90), (110, 126)): ctx.move_to(X(a_), Y(104)); ctx.line_to(X(b_), Y(104)); ctx.stroke()
    dust(ctx, t, .5, 1.01)
    if out > 0:   # cierre en Umbra
        ctx.set_source_rgba(*INK, .9*out); ctx.paint()
        if t > T_OUT + .3:
            ppx, ppy = 860, 1250
            N.punto2(ctx, ppx, ppy, 120, (-.5, -.3), 'celebra' if t > T_OUT + 2.4 else 'atento', .15 if 2.0 < (t % 2.3) < 2.08 else 1, t)
    arr = np.ndarray((H, W, 4), np.uint8, surf.get_data())[:, :, [2, 1, 0, 3]].copy()
    img = Image.fromarray(arr, 'RGBA'); img.alpha_composite(text_layer(t, out))
    return img.convert('RGB')

if __name__ == '__main__':
    only = [float(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else None
    ts = only if only else [i/FPS for i in range(int(DUR*FPS))]
    for n, t in enumerate(ts):
        frame(t).save(f'{OUT}/f{n:05d}.jpg', quality=92)
    print('ok', len(ts))
