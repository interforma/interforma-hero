"""Reel de Año Nuevo de Punto en «píxeles 3D» (30 s, 1080×1920, 30 fps).
Azotea de noche con mesa de vóxeles: Doña Rosa, Fer y Carla detrás de la mesa, el gato arriba de ella,
Punto al frente. Llegan Zarpio (cotización de fletes) y Kilo (Libreta de Fierros), que salen a producción
en 2027. El «2026» de vóxeles se desarma y se arma «2027» con fuegos artificiales de píxeles.
Mascotas según sus directrices: solo ojos Umbra, sin boca ni brazos (Punto DESIGN.md §4, Zarpio
comex.interforma.digital/sistema-de-diseno, Kilo «Libreta de Fierros · mascota», tono A fucsia).
Uso: python3 anonuevo_reel.py <carpeta_salida> [t1,t2,...]"""
import math, os, sys, random
import numpy as np
import cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont
_argv = sys.argv; sys.argv = [_argv[0], '/tmp/_nav_unused']
import navidad_reel as N
sys.argv = _argv

W, H, FPS, DUR = 1080, 1920, 30, 30.0
OUT = sys.argv[1] if len(sys.argv) > 1 else 'frames_an'
os.makedirs(OUT, exist_ok=True)
hx, mixc, clamp, prog, eout, eback = N.hx, N.mixc, N.clamp, N.prog, N.eout, N.eback
INK, E, PAPEL, CIELO, E800, GOLD = N.INK, N.E, N.PAPEL, N.CIELO, N.E800, N.GOLD
PIEDRA, PIEDRA_C = hx('#BEB8AE'), hx('#E4E3DF')
MAREA, MAREA_L, MAREA_8, MAREA_6 = hx('#35A89F'), hx('#5FB8B0'), hx('#17616A'), hx('#2C9C94')
FUC, FUC_L, FUC_D = hx('#D45FA0'), hx('#ECA6CB'), hx('#7A2350')
SKIN, SKIN2, HAIR_G, HAIR_D = hx('#E2B48F'), hx('#D6A07C'), hx('#A39A90'), hx('#3A2E25')
DENIM, DENIM_D, CARLA_SH, WOOD, WOOD_D = hx('#7E9DB0'), hx('#5F7F93'), hx('#5C534A'), hx('#C9A27E'), hx('#A9825F')
NIGHT_T, NIGHT_B = hx('#1F1813'), hx('#3A2E25')
rnd = random.Random(3112)

# ---------- tiempos ----------
T_ROSA, T_FER, T_CARLA, T_CAT = 4.9, 5.6, 6.3, 7.3
T_ZAR, T_KILO = 11.2, 12.4
T_LED_Z, T_LED_K = 15.0, 15.5
T_COUNT = (18.7, 19.5, 20.3)
T_BOOM, T_NEW = 21.2, 22.0           # el 6 explota / el 7 queda armado
T_OUT = 25.6

# ---------- dígitos de vóxeles ----------
FONT = {'2': ['111', '001', '111', '100', '111'], '0': ['111', '101', '101', '101', '111'],
        '6': ['111', '100', '111', '101', '111'], '7': ['111', '001', '010', '010', '010']}
def digit_cells(ch, x0):
    return [(x0 + c, 4 - r) for r, row in enumerate(FONT[ch]) for c, v in enumerate(row) if v == '1']
DIG = []   # [x, y, col, grupo, t_llegada, origen, giro]
COLS = [E, GOLD, E, PAPEL, E]
for n, ch in enumerate('202'):
    for (x, y) in digit_cells(ch, -7 + n*4):
        DIG.append([x, y, COLS[(x+y) % 5] if rnd.random() < .25 else E, 'fijo', .6 + rnd.random()*1.6,
                    (rnd.uniform(-14, 14), rnd.uniform(14, 26), rnd.uniform(-8, 4)), rnd.uniform(-3, 3)])
SIX = [[x, y, E, 'seis', .6 + rnd.random()*1.6, (rnd.uniform(-14, 14), rnd.uniform(14, 26), rnd.uniform(-8, 4)), rnd.uniform(-3, 3),
        (rnd.uniform(-1, 1), rnd.uniform(.2, 1.2), rnd.uniform(-.4, .6))] for (x, y) in digit_cells('6', 5)]
SEVEN = [[x, y, GOLD, 'siete', T_BOOM + .5 + rnd.random()*.5, (5 + rnd.uniform(-6, 6), rnd.uniform(8, 16), rnd.uniform(-6, 4)), rnd.uniform(-3, 3)]
         for (x, y) in digit_cells('7', 5)]

def dproj(p, ang, t):
    # el número flota y gira apenas sobre la ciudad
    x, y, z = p
    return N.project((x + .5 - 1, y, z), ang, 540, 1000 + 10*math.sin(t*1.3), 56)

# ---------- ciudad de fondo (cerros con casas, pixel art plano) ----------
HOUSES = []
for layer, (base, hgt, col, n) in enumerate([(1230, 260, hx('#2C231C'), 16), (1290, 200, hx('#342920'), 13)]):
    for i in range(n):
        x = i*(W/(n-1)) + rnd.uniform(-20, 20)
        yb = base - hgt*(.5 + .5*math.sin(i*.9 + layer*2))
        w = rnd.choice([54, 66, 78]); h = rnd.choice([48, 60, 84])
        wins = [(rnd.randrange(0, w-12, 12), rnd.randrange(8, h-12, 14), rnd.random()) for _ in range(rnd.randrange(1, 4))]
        HOUSES.append((layer, x, yb, w, h, col, wins))
STARS = [(rnd.random()*W, rnd.random()*1000, rnd.random()*6.28, rnd.choice([4, 4, 6])) for _ in range(110)]

def sky(ctx, t):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *NIGHT_T); g.add_color_stop_rgb(.65, *NIGHT_B); g.add_color_stop_rgb(1, *hx('#4A3A2E'))
    ctx.set_source(g); ctx.paint()
    for (x, y, ph, s) in STARS:
        a = .25 + .35*(.5 + .5*math.sin(t*2.2 + ph))
        ctx.set_source_rgba(*PAPEL, a); ctx.rectangle(round(x/4)*4, round(y/4)*4, s, s); ctx.fill()
    # luna de píxeles
    ctx.set_source_rgba(*PIEDRA_C, .92)
    for i in range(-5, 6):
        for j in range(-5, 6):
            if i*i + j*j <= 26: ctx.rectangle(880 + i*10, 640 + j*10, 10, 10)
    ctx.fill()
    ctx.set_source_rgba(*PIEDRA, .6)
    for (i, j) in ((-2, -1), (1, 2), (2, -2), (-1, 2)): ctx.rectangle(880 + i*10, 640 + j*10, 10, 10)
    ctx.fill()

def city(ctx, t):
    for layer in (0, 1):
        pts = [(h[1], h[2]) for h in HOUSES if h[0] == layer]
        col = [h[5] for h in HOUSES if h[0] == layer][0]
        ctx.set_source_rgb(*col); ctx.move_to(-20, H)
        for x, yb in pts: ctx.line_to(x, yb + 30)
        ctx.line_to(W+20, H); ctx.close_path(); ctx.fill()
        for (_, x, yb, w, h, c, wins) in [hh for hh in HOUSES if hh[0] == layer]:
            ctx.set_source_rgb(*mixc(c, PAPEL, .07 + .04*layer)); ctx.rectangle(round(x - w/2), round(yb - h + 30), w, h); ctx.fill()
            ctx.move_to(round(x - w/2) - 6, round(yb - h + 30)); ctx.line_to(round(x), round(yb - h + 6)); ctx.line_to(round(x + w/2) + 6, round(yb - h + 30)); ctx.close_path(); ctx.fill()
            for (wx_, wy, ph) in wins:
                on = .55 + .45*(math.sin(t*.7 + ph*9) > -.6)
                ctx.set_source_rgba(*GOLD, .75*on); ctx.rectangle(round(x - w/2 + 6 + wx_), round(yb - h + 30 + wy), 10, 10); ctx.fill()

# ---------- fuegos artificiales de píxeles ----------
FW_COLS = [E, GOLD, MAREA, FUC, CIELO, PAPEL]
FW = []
for t0, x, y, c in [(2.2, 230, 560, 1), (3.6, 860, 470, 4), (8.6, 160, 420, 0), (13.8, 900, 420, 2), (16.6, 200, 480, 3)]:
    FW.append((t0, x, y, FW_COLS[c], 26, .7))
for k in range(14):
    FW.append((T_BOOM + .2 + k*.32 + rnd.random()*.15, rnd.uniform(120, 960), rnd.uniform(330, 760), FW_COLS[k % 6], 38, 1.0))
for k in range(8):
    FW.append((T_OUT + .4 + k*.5, rnd.uniform(140, 940), rnd.uniform(700, 980), FW_COLS[(k+2) % 6], 30, .8))
FW_PARTS = [[(rnd.random()*6.283, .55 + .45*rnd.random()) for _ in range(f[4])] for f in FW]

def fireworks(ctx, t):
    for f, parts in zip(FW, FW_PARTS):
        t0, x, y, col, n, big = f
        tr = t - t0
        if tr < 0 or tr > 2.6: continue
        if tr < .55:   # cohete
            u = eout(tr/.55); ry = 1300 + (y - 1300)*u
            for k in range(5):
                ctx.set_source_rgba(*col, (1 - k/5)*.9); ctx.rectangle(round(x/6)*6, round((ry + k*18)/6)*6, 8, 8); ctx.fill()
            continue
        dt = tr - .55; a = 1 - dt/2.05
        if dt < .12:
            gl = cairo.RadialGradient(x, y, 0, x, y, 260*big); gl.add_color_stop_rgba(0, *col, .35*(1 - dt/.12)); gl.add_color_stop_rgba(1, *col, 0)
            ctx.set_source(gl); ctx.paint()
        for i, (ang, sp) in enumerate(parts):
            r = 380*big*sp*eout(min(1, dt/1.2))
            px, py = x + math.cos(ang)*r, y + math.sin(ang)*r + 90*dt*dt
            s = 16*big*(1 - .5*dt/2.05) if i % 3 else 10
            c = col if i % 4 else PAPEL
            ctx.set_source_rgba(*c, max(0, a)*(.6 + .4*((math.sin(t*20 + i) > 0)))); ctx.rectangle(round(px/6)*6, round(py/6)*6, s, s); ctx.fill()

# ---------- personas (detrás de la mesa; y = línea de la mesa) ----------
def person(ctx, x, y, s, who, mood, t, arms_up=0.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s*(1 + .012*math.sin(t*2.4)))
    shirt = {'rosa': E800, 'fer': DENIM, 'carla': CARLA_SH}[who]
    skin = SKIN2 if who == 'fer' else SKIN
    hair = {'rosa': HAIR_G, 'fer': HAIR_D, 'carla': HAIR_D}[who]
    hy = -330
    def circ(cx, cy, r, col): ctx.set_source_rgb(*col); ctx.arc(cx, cy, r, 0, 6.283); ctx.fill()
    def rrect(x0, y0, w, h, r, col):
        ctx.set_source_rgb(*col); ctx.new_sub_path(); ctx.arc(x0+w-r, y0+r, r, -math.pi/2, 0); ctx.arc(x0+w-r, y0+h-r, r, 0, math.pi/2)
        ctx.arc(x0+r, y0+h-r, r, math.pi/2, math.pi); ctx.arc(x0+r, y0+r, r, math.pi, 3*math.pi/2); ctx.close_path(); ctx.fill()
    if who in ('fer', 'carla'):   # pelo largo detrás
        ctx.set_source_rgb(*hair); ctx.move_to(-96, hy+150); ctx.curve_to(-130, hy-60, 130, hy-60, 96, hy+150); ctx.close_path(); ctx.fill()
    # brazos (detrás del cuerpo cuando celebran)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_width(46)
    for sg in (-1, 1):
        sx, sy = sg*96, -150
        hxp, hyp = sg*60, -20
        ux, uy = sg*170, -560
        ex, ey = hxp + (ux - hxp)*arms_up, hyp + (uy - hyp)*arms_up
        ctx.set_source_rgb(*shirt); ctx.move_to(sx, sy); ctx.curve_to(sg*140, -110 - 200*arms_up, ex, ey + 60, ex, ey); ctx.stroke()
        circ(ex, ey, 24, skin)
    rrect(-118, -250, 236, 300, 96, shirt)
    if who == 'rosa':
        rrect(-72, -190, 144, 230, 20, PAPEL)
        ctx.set_source_rgb(*PIEDRA); ctx.set_line_width(4); ctx.rectangle(-40, -110, 80, 44); ctx.stroke()
    elif who == 'fer':
        ctx.set_source_rgb(*PAPEL); ctx.move_to(-58, -250); ctx.line_to(-58, 50); ctx.line_to(58, 50); ctx.line_to(58, -250); ctx.close_path(); ctx.fill()
        ctx.set_source_rgb(*DENIM_D)
        for sg in (-1, 1): ctx.move_to(sg*58, -250); ctx.line_to(sg*22, -110); ctx.line_to(sg*58, -60); ctx.close_path(); ctx.fill()
    else:
        ctx.set_source_rgb(*PAPEL); ctx.move_to(-40, -250); ctx.line_to(0, -200); ctx.line_to(40, -250); ctx.close_path(); ctx.fill()
    ctx.set_source_rgb(*skin); ctx.rectangle(-20, -282, 40, 40); ctx.fill()
    if who == 'rosa': circ(6, hy-92, 36, hair)
    circ(0, hy, 80 if who != 'fer' else 78, skin)
    ctx.set_source_rgb(*hair)
    if who == 'rosa':
        ctx.move_to(-82, hy+6); ctx.arc(0, hy+6, 82, math.pi, 2*math.pi); ctx.curve_to(40, hy-46, 0, hy-40, -82, hy+6); ctx.close_path(); ctx.fill()
    elif who == 'fer':
        ctx.move_to(-82, hy+20); ctx.curve_to(-84, hy-80, -40, hy-84, 6, hy-84); ctx.curve_to(86, hy-80, 84, hy-40, 82, hy+10)
        ctx.curve_to(40, hy-56, 0, hy-40, -30, hy-28); ctx.curve_to(-60, hy-14, -70, hy, -82, hy+20); ctx.close_path(); ctx.fill()
        ctx.set_source_rgb(*E); ctx.set_line_width(5)
        for sg in (-1, 1): ctx.arc(sg*80, hy+46, 11, 0, 6.283); ctx.stroke()
    else:
        ctx.move_to(-84, hy+4); ctx.arc(0, hy+4, 84, math.pi, 2*math.pi); ctx.curve_to(30, hy-40, -10, hy-30, -84, hy+4); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(*E, .33)
    for sg in (-1, 1): ctx.arc(sg*46, hy+30, 13, 0, 6.283); ctx.fill()
    blink = .15 if (t + {'rosa': 0, 'fer': 1.1, 'carla': 2.2}[who]) % 3.6 < .13 else 1
    ctx.set_source_rgb(*INK); ctx.set_line_width(5)
    for sg in (-1, 1):
        ex, ey = sg*30, hy + 8
        if mood == 'happy':
            ctx.move_to(ex-9, ey+4); ctx.curve_to(ex-4, ey-6, ex+4, ey-6, ex+9, ey+4); ctx.stroke()
        else:
            ctx.save(); ctx.translate(ex, ey); ctx.scale(1, (1.3 if mood == 'surprised' else 1.25)*blink); ctx.arc(0, 0, 7 if mood == 'surprised' else 5.8, 0, 6.283); ctx.restore(); ctx.fill()
        if who == 'rosa': ctx.arc(ex, ey, 22, 0, 6.283); ctx.stroke()
    if who == 'rosa': ctx.move_to(-8, hy+8); ctx.line_to(8, hy+8); ctx.stroke()
    if mood == 'happy':
        ctx.move_to(-18, hy+44); ctx.curve_to(-10, hy+60, 10, hy+60, 18, hy+44); ctx.close_path()
        ctx.set_source_rgb(*PAPEL); ctx.fill_preserve(); ctx.set_source_rgb(*INK); ctx.stroke()
    elif mood == 'surprised':
        ctx.save(); ctx.translate(0, hy+48); ctx.scale(1, 1.2); ctx.arc(0, 0, 9, 0, 6.283); ctx.restore(); ctx.fill()
    else:
        ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.move_to(-14, hy+46); ctx.curve_to(-6, hy+52, 6, hy+52, 14, hy+46); ctx.stroke()
    ctx.restore()

# ---------- mascotas (solo ojos Umbra, sin boca ni brazos) ----------
def oval(ctx, x, y, rx, ry):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, max(.01, ry)); ctx.arc(0, 0, 1, 0, 6.283); ctx.restore(); ctx.fill()

def shadow(ctx, x, y, rx, a=.25):
    ctx.save(); ctx.set_source_rgba(0, 0, 0, a); ctx.translate(x, y); ctx.scale(rx, rx*.16); ctx.arc(0, 0, 1, 0, 6.283); ctx.fill(); ctx.restore()

def chevrons(ctx, x, y, dx, w, h, lw):
    ctx.set_source_rgb(*INK); ctx.set_line_width(lw); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    for sg in (-1, 1): ctx.move_to(x + sg*dx - w, y + h/2); ctx.line_to(x + sg*dx, y - h/2); ctx.line_to(x + sg*dx + w, y + h/2); ctx.stroke()

def zarpio(ctx, x, y, s, mood, t, look=0.0):
    """Zarpio, el contenedor (caja 120 del sistema de diseño). (x, y) = base."""
    blink = .12 if (t + .7) % 4.1 < .12 else 1
    shadow(ctx, x, y + 2, 40*s)
    ctx.save(); ctx.translate(x, y)
    if mood == 'saluda': ctx.rotate(-.12)
    if mood == 'espera': ctx.scale(1.06, .94)
    ctx.scale(s, s); ctx.translate(-60, -110)
    ctx.set_source_rgb(*MAREA); ctx.new_sub_path()
    for (cx_, cy_, a0) in ((88, 40, -math.pi/2), (88, 98, 0), (32, 98, math.pi/2), (32, 40, math.pi)): ctx.arc(cx_, cy_, 12, a0, a0 + math.pi/2)
    ctx.close_path(); ctx.fill()
    ctx.set_source_rgb(*MAREA_L); ctx.move_to(20, 45); ctx.line_to(20, 40); ctx.arc(32, 40, 12, math.pi, 1.5*math.pi); ctx.line_to(88, 28); ctx.arc(88, 40, 12, 1.5*math.pi, 2*math.pi); ctx.line_to(100, 45); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(*MAREA_8, .35); ctx.set_line_width(2.5)
    for xx in (34, 86): ctx.move_to(xx, 54); ctx.line_to(xx, 100); ctx.stroke()
    ex = 3*look
    ctx.set_source_rgb(*INK)
    if mood == 'celebra':
        ctx.set_line_width(4); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for cx_ in (50, 70): ctx.move_to(cx_-6, 70); ctx.curve_to(cx_-3, 62, cx_+3, 62, cx_+6, 70); ctx.stroke()
    else:
        for cx_ in (50, 70): oval(ctx, cx_ + ex, 68, 6.5, 9.5*blink)
        if blink > .5:
            ctx.set_source_rgb(*PAPEL)
            for cx_ in (52, 72): ctx.arc(cx_ + ex, 64, 2, 0, 6.283); ctx.fill()
    ctx.restore()
    if mood == 'celebra':
        ctx.set_source_rgb(*MAREA_8)
        for i, (dx, dy, sz) in enumerate(((-62, -110, 10), (58, -96, 7), (64, -40, 8), (-60, -44, 6))):
            k = .6 + .4*math.sin(t*6 + i*1.9)
            ctx.rectangle(x + dx*s/2 - sz*k/2, y + dy*s/2 - sz*k/2, sz*k, sz*k); ctx.fill()

def kilo(ctx, x, y, s, mood, t, look=0.0):
    """Kilo, la pesa rusa fucsia (caja 200 de «Libreta de Fierros · mascota», tono A). (x, y) = base."""
    blink = .12 if (t + 1.9) % 3.9 < .12 else 1
    shadow(ctx, x, y + 2, (40 if mood == 'celebra' else 58)*s*.9)
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    if mood == 'saluda': ctx.rotate(-math.radians(8))
    if mood == 'descansa': ctx.scale(1.07, .93)
    if mood == 'celebra': ctx.translate(0, -16)
    ctx.translate(-100, -186)
    ctx.set_source_rgb(*FUC); ctx.set_line_width(20)
    ctx.move_to(66, 98); ctx.line_to(66, 72); ctx.arc(100, 72, 34, math.pi, 2*math.pi); ctx.line_to(134, 98); ctx.stroke()
    ctx.arc(100, 126, 60, 0, 6.283); ctx.fill()
    ctx.rectangle(72, 176, 56, 10); ctx.fill()
    ctx.set_source_rgb(*FUC_L); ctx.set_line_width(8); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.arc(108, 154, 50, math.radians(197), math.radians(240)); ctx.stroke()
    ctx.translate(100 + 3*look, 128)
    ctx.set_source_rgb(*INK)
    if mood == 'celebra':
        chevrons(ctx, 0, 0, 18, 11, 13, 7)
    elif mood == 'descansa':
        ctx.set_line_width(7)
        for sg in (-1, 1): ctx.move_to(sg*18 - 10, 0); ctx.curve_to(sg*18 - 5, 9, sg*18 + 5, 9, sg*18 + 10, 0); ctx.stroke()
    else:
        for sg in (-1, 1): oval(ctx, sg*18, 0, 9, 16*blink)
    ctx.restore()
    if mood == 'saluda':
        ctx.set_source_rgb(*INK); ctx.set_line_width(5*s); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for (a, b, c, d) in ((176, 44, 186, 34), (182, 62, 196, 59), (162, 30, 165, 17)):
            ctx.move_to(x + (a-100)*s, y + (b-186)*s); ctx.line_to(x + (c-100)*s, y + (d-186)*s); ctx.stroke()
    if mood == 'celebra':
        ctx.set_source_rgb(*FUC_D)
        for i, (cx_, cy_, sz) in enumerate(((12, 34, 11), (186, 42, 10), (178, 96, 8), (18, 96, 9), (40, 14, 7), (156, 10, 8))):
            k = .6 + .4*math.sin(t*6 + i*1.3)
            ctx.rectangle(x + (cx_-100)*s - sz*s*k/2, y + (cy_-186)*s - sz*s*k/2, sz*s*k, sz*s*k); ctx.fill()

# ---------- chips de texto en el mundo ----------
def chip(d, cx, y, text, bg, fg, a, size=24):
    if a <= 0: return
    f = ImageFont.truetype(f'{N.FONTS}/jetbrains-mono-latin-400-normal.ttf', size)
    w = d.textlength(text, font=f) + 36
    d.rounded_rectangle((cx - w/2, y, cx + w/2, y + size + 22), (size + 22)//2, fill=tuple(int(c*255) for c in bg) + (int(255*a),))
    d.text((cx - w/2 + 18, y + 10), text, font=f, fill=tuple(int(c*255) for c in fg) + (int(255*a),))

def led_chip(d, cx, y, text, led, a, t):
    if a <= 0: return
    f = ImageFont.truetype(f'{N.FONTS}/jetbrains-mono-latin-400-normal.ttf', 22)
    w = d.textlength(text, font=f) + 70
    d.rounded_rectangle((cx - w/2, y, cx + w/2, y + 46), 12, fill=(40, 31, 24, int(255*a)), outline=(92, 86, 78, int(255*a)), width=2)
    gl = .7 + .3*math.sin(t*5)
    d.ellipse((cx - w/2 + 18, y + 16, cx - w/2 + 32, y + 30), fill=tuple(int(c*255) for c in led) + (int(255*a*gl),))
    d.text((cx - w/2 + 46, y + 10), text, font=f, fill=tuple(int(c*255) for c in led) + (int(255*a),))

PH = [(.3, 4.4, [('31 de diciembre.', 'L'), ('Último día de 2026.', 'E')]),
      (4.7, 8.0, [('Este año aprendimos', 'L'), ('con ellos.', 'E')]),
      (8.2, 10.9, [('Y el gato aprobó', 'L'), ('cada paso.', 'E')]),
      (11.0, 14.5, [('En 2027', 'L'), ('llegan dos más.', 'E')]),
      (14.7, 18.4, [('Zarpio y Libreta', 'L'), ('de Fierros salen', 'L'), ('a producción.', 'E')]),
      (22.4, T_OUT - .2, [('¡Feliz 2027!', 'E')])]

def text_layer(t, anchors):
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    a = prog(t, .2, .6)
    mono = ImageFont.truetype(f'{N.FONTS}/jetbrains-mono-latin-400-normal.ttf', 30)
    lab = 'PUNTO · AÑO NUEVO 2027'
    w = d.textlength(lab, font=mono) + 64
    d.rounded_rectangle((64, 100, 64+w, 164), 32, fill=(238, 110, 67, int(255*a)))
    d.text((96, 113), lab, font=mono, fill=(40, 31, 24, int(255*a)))
    if t < T_OUT:
        for a0, b0, lines in PH:
            for i, (s, c) in enumerate(lines):
                k = min(eout(prog(t, a0 + i*.12, a0 + i*.12 + .4)), 1 - prog(t, b0-.25, b0))
                if k <= 0: continue
                N.label(d, (64, 230 + i*100 + 18*(1-k)), s, 120 if s.startswith('¡') else 88, E if c == 'E' else PAPEL, k)
        # cuenta regresiva
        for n, t0 in enumerate(T_COUNT):
            k = eback(prog(t, t0, t0 + .3)) * (1 - prog(t, t0 + .6, t0 + .8))
            if k > 0:
                f = ImageFont.truetype(f'{N.FONTS}/outfit-latin-wght-normal.ttf', int(300*k))
                try: f.set_variation_by_axes([600])
                except Exception: pass
                s = str(3 - n); tw = d.textlength(s, font=f)
                d.text((540 - tw/2, 200 + 150*(1-k)), s, font=f, fill=tuple(int(c*255) for c in (E if n == 2 else PAPEL)) + (int(255*min(1, k)),))
    else:
        k1, k2, k3 = [eout(prog(t, T_OUT + x, T_OUT + x + .5)) for x in (.2, .9, 1.8)]
        N.label(d, (64, 230 + 20*(1-k1)), 'Feliz 2027', 120, PAPEL, k1)
        N.label(d, (64, 380 + 20*(1-k2)), 'Gracias por este año.', 72, E, k2)
        N.label(d, (64, 1700), 'Equipo Interforma', 40, PAPEL, k3, 'manrope', 700)
        N.label(d, (64, 1764), 'interforma.digital', 30, E, k3, 'mono')
    # etiquetas de personajes y mascotas
    lab_out = 1 - prog(t, 10.6, 11.0)
    for key, t0, text in (('rosa', T_ROSA, 'Doña Rosa · ferretería'), ('fer', T_FER, 'Fer · tienda de ropa'), ('carla', T_CARLA, 'Carla · ventas')):
        cx, cy = anchors[key]
        chip(d, cx, cy + 14, text, PAPEL, INK, min(eout(prog(t, t0 + .3, t0 + .7)), lab_out), 22)
    zo = 1 - prog(t, 18.4, 18.8)
    cx, cy = anchors['zarpio']; chip(d, cx, cy + 22, 'Zarpio · fletes', MAREA, INK, min(eout(prog(t, T_ZAR + .6, T_ZAR + 1.0)), 1 - prog(t, T_LED_Z, T_LED_Z + .2)), 22)
    led_chip(d, cx, cy + 22, 'EN PRODUCCIÓN', MAREA, min(eout(prog(t, T_LED_Z, T_LED_Z + .3)), zo), t)
    cx, cy = anchors['kilo']; chip(d, cx, cy + 22, 'Kilo · Libreta de Fierros', FUC, INK, min(eout(prog(t, T_KILO + .6, T_KILO + 1.0)), 1 - prog(t, T_LED_K, T_LED_K + .2)), 22)
    led_chip(d, cx, cy + 22, 'EN PRODUCCIÓN', FUC_L, min(eout(prog(t, T_LED_K, T_LED_K + .3)), zo), t)
    return img

# ---------- escena ----------
FLOOR = [(i, k) for i in range(-11, 12) for k in range(-2, 9)]
TABLE = [(i, k) for i in range(-5, 6) for k in (0,)]
def draw_polys(ctx, items):
    items.sort(key=lambda it: it[0])
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    for _, polys in items:
        for pts, col in polys:
            ctx.move_to(*pts[0])
            for p in pts[1:]: ctx.line_to(*p)
            ctx.close_path(); ctx.set_source_rgb(*col); ctx.fill_preserve()
            ctx.set_source_rgba(*INK, .35); ctx.set_line_width(1.2); ctx.stroke()

def frame(t):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(surf)
    sky(ctx, t)
    fireworks(ctx, t)
    city(ctx, t)
    # número de vóxeles
    dang = .35*math.sin(t*.45)
    items = []
    for v in DIG + SIX:
        x, y, col, kind, t0, (ox, oy, oz), sp = v[:7]
        u = prog(t, t0, t0 + .9)
        if u <= 0: continue
        e = eback(u)
        pos = (ox + (x-ox)*e, oy + (y-oy)*e, oz*(1-e))
        size = (.35 + .65*eout(u))*.94; spin = sp*(1-eout(u))
        if kind == 'seis' and t > T_BOOM:
            dt = t - T_BOOM; vx, vy, vz = v[7]
            if dt > 1.4: continue
            pos = (pos[0] + vx*9*dt, pos[1] + vy*9*dt - 9*dt*dt, pos[2] + vz*9*dt)
            size *= 1 - dt/1.4; spin = 6*dt*vx
        if kind == 'seis' and T_BOOM - .5 < t < T_BOOM:
            pos = (pos[0] + .12*math.sin(t*60 + y), pos[1], pos[2])
        if t > T_NEW and kind == 'fijo': col = mixc(col, GOLD, .5*math.sin(math.pi*prog(t, T_NEW, T_NEW + .8)))
        items.append(cube_world(pos, size, col, dang, spin, t))
    for v in SEVEN:
        x, y, col, kind, t0, (ox, oy, oz), sp = v
        u = prog(t, t0, t0 + .7)
        if u <= 0: continue
        e = eback(u)
        pos = (ox + (x-ox)*e, oy + (y-oy)*e, oz*(1-e))
        items.append(cube_world(pos, (.35 + .65*eout(u))*.94, col, dang, sp*(1-eout(u)), t))
    draw_polys(ctx, items)
    # halo del número nuevo
    if t > T_NEW:
        hk = prog(t, T_NEW, T_NEW + .4) * (.6 + .4*math.sin(t*3))
        g = cairo.RadialGradient(540, 960, 0, 540, 960, 520); g.add_color_stop_rgba(0, *GOLD, .18*hk); g.add_color_stop_rgba(1, *GOLD, 0)
        ctx.set_source(g); ctx.paint()
    # azotea
    ang = .08*math.sin(t*.35); cx, cy, sc = 540, 1557, 84
    fl = []
    for (i, k) in FLOOR:
        base = PIEDRA_C if (i + k) % 2 else mixc(PIEDRA_C, PIEDRA, .45)
        fl.append(N.cube_polys((i, -.5, k), 1, mixc(base, NIGHT_B, .35), ang, cx, cy, sc))
    # guirnalda de luces sobre la mesa
    draw_polys(ctx, fl)
    anchors = {}
    hum = [('rosa', -3.4, T_ROSA), ('fer', 0, T_FER), ('carla', 3.4, T_CARLA)]
    party = t > T_BOOM + .3
    for who, x, t0 in hum:
        k = prog(t, t0, t0 + .5)
        sx, sy, _ = N.project((x, 2.0, 0), ang, cx, cy, sc)
        anchors[who] = (sx, sy)
        if k <= 0: continue
        up = (1 - eback(k))*260
        mood = 'happy' if (party or (T_ZAR + .2 < t < T_ZAR + 1.4 and who == 'fer') or t0 + .4 < t < t0 + 1.6) else ('surprised' if T_BOOM - .4 < t < T_BOOM + .3 else 'ok')
        arms = eout(prog(t, T_BOOM + .3 + .15*(x/3.4), T_BOOM + .8)) * (1 - .3*(.5 + .5*math.sin(t*5 + x)))
        person(ctx, sx, sy + up, .55, who, mood, t, arms)
    # mesa
    tb = []
    for (i, k) in TABLE:
        tb.append(N.cube_polys((i, .5, k), 1, WOOD_D, ang, cx, cy, sc))
        tb.append(N.cube_polys((i, 1.5, k), 1, WOOD if i % 2 else mixc(WOOD, PAPEL, .15), ang, cx, cy, sc))
    # vasos y torta de vóxeles
    for (i, c) in ((-4.6, CIELO), (-1.8, GOLD), (1.7, CIELO), (4.4, GOLD)):
        tb.append(N.cube_polys((i, 2.25, .1), .5, c, ang, cx, cy, sc))
    tb.append(N.cube_polys((-.9, 2.4, .1), .8, PAPEL, ang, cx, cy, sc)); tb.append(N.cube_polys((-.9, 3.0, .1), .4, E, ang, cx, cy, sc))
    draw_polys(ctx, tb)
    # luces colgantes
    lx0, ly0, _ = N.project((-6.5, 6.4, -.6), ang, cx, cy, sc); lx1, ly1, _ = N.project((6.5, 6.4, -.6), ang, cx, cy, sc)
    for n in range(21):
        u = n/20; lx = lx0 + (lx1-lx0)*u; ly = ly0 + (ly1-ly0)*u + 60*math.sin(math.pi*u)
        on = .6 + .4*math.sin(t*4 + n*1.7)
        ctx.set_source_rgba(*[GOLD, E, PAPEL][n % 3], on); ctx.rectangle(round(lx/4)*4 - 6, round(ly/4)*4 - 6, 12, 12); ctx.fill()
    # gato sobre la mesa
    gx, gy, _ = N.project((5.0, 2.0, 0), ang, cx, cy, sc)
    if t > T_CAT:
        jk = prog(t, T_CAT, T_CAT + .5)
        jx = gx + 200*(1 - eout(jk)); jy = gy - 220*math.sin(math.pi*jk) * (1 - jk*.0)
        ctx.save(); ctx.translate(jx, jy); ctx.scale(.72, .72); N.cat_full(ctx, 0, 0, 1, t); ctx.restore()
    # mascotas al frente
    fx = lambda x: N.project((x, 0, 4.2), ang, cx, cy, sc)[:2]
    zx, zy = fx(3.5); kx, ky = fx(-3.5); px, py = fx(0)
    anchors['zarpio'] = (zx, zy); anchors['kilo'] = (kx, ky)
    if t > T_KILO:
        u = prog(t, T_KILO, T_KILO + .8)
        bx = kx - 420*(1 - eout(u)); by = ky - 160*abs(math.sin(math.pi*u*2))*(1 - u)
        if party: by -= 60*abs(math.sin((t - T_BOOM)*4.4 + 1))
        mood = 'saluda' if u < 1 or t < T_KILO + 1.6 else ('celebra' if party or T_LED_K < t < T_LED_K + 1.2 else 'atento')
        if T_BOOM - .5 < t < T_BOOM + .3: mood = 'atento'
        if t > T_OUT + 2.6: mood = 'descansa'
        kilo(ctx, bx, by, 1.2, mood, t, look=.6)
    if t > T_ZAR:
        u = prog(t, T_ZAR, T_ZAR + .55)
        bx = zx; by = zy - 900*(1 - eout(u))
        sq = math.sin(math.pi*prog(t, T_ZAR + .55, T_ZAR + .85))
        if party: by -= 60*abs(math.sin((t - T_BOOM)*4.4))
        mood = 'saluda' if T_ZAR + .6 < t < T_ZAR + 1.9 else ('celebra' if party or T_LED_Z < t < T_LED_Z + 1.2 else 'atento')
        if sq > .05: mood = 'espera'
        zarpio(ctx, bx, by, 1.9, mood, t, look=-.6)
    # Punto
    if t > .8:
        u = prog(t, .8, 1.4)
        ppx = px; ppy = py - 100 + 600*(1 - eback(u))
        if party: ppy -= 90*abs(math.sin((t - T_BOOM)*4.4 + 2))
        mood = 'atento'; look = (0, -.6)
        if 1.4 < t < 2.4 or T_BOOM < t < T_BOOM + .9: mood = 'sorpresa'
        if T_ROSA < t < T_CARLA + 1.2: look = (-.8 + 1.6*prog(t, T_ROSA, T_CARLA + .6), -.8)
        if T_CAT < t < T_CAT + 1.2: look = (.9, -.6)
        if T_ZAR < t < T_KILO: look = (.9, 0); mood = 'sorpresa' if t < T_ZAR + 1 else 'atento'
        if T_KILO < t < T_KILO + 1.4: look = (-.9, 0)
        if 15.0 < t < 16.8: mood = 'celebra'
        if T_COUNT[0] - .2 < t < T_BOOM: mood = 'piensa'; look = (0, -1)
        if party: mood = 'celebra'
        blink = .15 if 2.0 < (t % 2.3) < 2.08 else 1
        shadow(ctx, ppx, py + 2, 92, .25*(1 - .5*clamp((py - 100 - ppy)/90)))
        N.punto2(ctx, ppx, ppy, 100, look, mood, blink if mood in ('atento', 'piensa') else 1, t, shadow=False)
    arr = np.ndarray((H, W, 4), np.uint8, surf.get_data())[:, :, [2, 1, 0, 3]].copy()
    img = Image.fromarray(arr, 'RGBA'); img.alpha_composite(text_layer(t, anchors))
    return img.convert('RGB')

def cube_world(pos, size, col, dang, spin, t):
    """Cubo del número: misma luz del motor, centrado sobre la ciudad y flotando."""
    c = (pos[0], pos[1], pos[2] - 4)
    return N.cube_polys(c, size, col, dang, 540, 1110 + 10*math.sin(t*1.3), 54, spin)

if __name__ == '__main__':
    only = [float(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else None
    ts = only if only else [i/FPS for i in range(int(DUR*FPS))]
    for n, t in enumerate(ts):
        frame(t).save(f'{OUT}/f{n:05d}.jpg', quality=92)
    print('ok', len(ts))
