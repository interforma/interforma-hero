"""Reel de Navidad de Punto en «píxeles 3D» (30 s, 1080×1920, 30 fps): la nieve arma un árbol de vóxeles,
Punto pone la estrella y el clima de la región no se decide (nieve → 31 °C → lluvia → arcoíris).
Uso: python3 navidad_reel.py <carpeta_salida> [t1,t2,...]"""
import math, os, sys, random
import numpy as np
import cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, DUR = 1080, 1920, 30, 30.0
OUT = sys.argv[1] if len(sys.argv) > 1 else 'frames'
os.makedirs(OUT, exist_ok=True)
FONTS = os.path.expanduser('~/.fonts')

def hx(c): return tuple(int(c[i:i+2], 16)/255 for i in (1, 3, 5))
INK, E, PAPEL, CIELO, E800 = hx('#281F18'), hx('#EE6E43'), hx('#F2F1EE'), hx('#CCE2ED'), hx('#9A3D1A')
SAGE, SAGE2, SAGE_D, GOLD, WOOD_D = hx('#A9BFA2'), hx('#8EA88A'), hx('#6F8A6C'), hx('#F2B544'), hx('#A9825F')
def mixc(a, b, t): return tuple(a[i]+(b[i]-a[i])*t for i in range(3))
def clamp(x, a=0, b=1): return max(a, min(b, x))
def prog(t, a, b): return clamp((t-a)/(b-a))
def eout(x): return 1-(1-x)**3
def eback(x, s=1.7): x -= 1; return 1+x*x*((s+1)*x+s)

rnd = random.Random(2512)

# ---------- vóxeles del árbol ----------
VOX = []
for y in range(13):
    r = 4.3 - y*0.32
    if y == 0: r = 0.9
    for i in range(-6, 7):
        for k in range(-6, 7):
            inside = lambda a, b, yy, rr: a*a+b*b <= rr*rr
            if y == 0:
                if abs(i) <= 0 and abs(k) <= 0: VOX.append([i, y, k, WOOD_D, 'tronco'])
                continue
            if not inside(i, k, y, r): continue
            edge = any(not inside(i+di, k+dk, y, r) for di, dk in ((1, 0), (-1, 0), (0, 1), (0, -1))) or y == 12 or not inside(i, k, y+1, 4.3-(y+1)*0.32)
            if not edge: continue
            u = rnd.random()
            col = E if u < .10 else GOLD if u < .15 else CIELO if u < .18 else [SAGE2, SAGE, SAGE_D][rnd.randrange(3)]
            VOX.append([i, y, k, col, 'hoja'])
GROUND = [(i, k) for i in range(-7, 8) for k in range(-7, 8) if i*i+k*k <= 46]
STAR = [(0, 14.0, 0)]   # la estrella es el cuadrado del isotipo, en dorado y girando
for v in VOX:
    v.append(.9 + (v[1]/12)*2.0 + rnd.random()*.45)                    # inicio del vuelo
    v.append((rnd.uniform(-14, 14), rnd.uniform(16, 30), rnd.uniform(-8, 8), rnd.uniform(-3, 3)))  # origen y giro

# ---------- nieve de píxeles ----------
SNOW = [(rnd.random()*W, rnd.random()*H, rnd.random(), rnd.random()*6.28, rnd.random() < .2) for _ in range(640)]

def project(p, ang, cx, cy, sc):
    x, y, z = p
    ca, sa = math.cos(ang), math.sin(ang)
    x, z = x*ca - z*sa, x*sa + z*ca
    pitch = math.radians(24); cp, sp = math.cos(pitch), math.sin(pitch)
    y, z = y*cp - z*sp, y*sp + z*cp
    return cx + x*sc, cy - y*sc, z

CUBE = [(-.5, -.5, -.5), (.5, -.5, -.5), (.5, .5, -.5), (-.5, .5, -.5), (-.5, -.5, .5), (.5, -.5, .5), (.5, .5, .5), (-.5, .5, .5)]
FACES = [((0, 1, 2, 3), (0, 0, -1)), ((4, 5, 6, 7), (0, 0, 1)), ((0, 1, 5, 4), (0, -1, 0)), ((3, 2, 6, 7), (0, 1, 0)), ((0, 3, 7, 4), (-1, 0, 0)), ((1, 2, 6, 5), (1, 0, 0))]
LIGHT = (-.45, .8, .4)

def rot_local(v, a):
    x, y, z = v; ca, sa = math.cos(a), math.sin(a)
    x, y = x*ca - y*sa, x*sa + y*ca
    x, z = x*ca - z*sa, x*sa + z*ca
    return (x, y, z)

def cube_polys(center, size, col, ang, cx, cy, sc, spin=0.0):
    polys = []
    pts = []
    for c in CUBE:
        lc = rot_local(c, spin) if spin else c
        pts.append(project((center[0]+lc[0]*size, center[1]+lc[1]*size, center[2]+lc[2]*size), ang, cx, cy, sc))
    for idx, n in FACES:
        nn = rot_local(n, spin) if spin else n
        # normal en cámara
        ca, sa = math.cos(ang), math.sin(ang)
        nx, nz = nn[0]*ca - nn[2]*sa, nn[0]*sa + nn[2]*ca
        pitch = math.radians(24); cp, sp = math.cos(pitch), math.sin(pitch)
        ny, nz2 = nn[1]*cp - nz*sp, nn[1]*sp + nz*cp
        if nz2 >= -0.02 and ny * 1 >= -2:  # visible hacia la cámara (z hacia el espectador)
            pass
        if nz2 < 0: continue
        lum = .62 + .38*max(0, nn[0]*LIGHT[0] + nn[1]*LIGHT[1] + nn[2]*LIGHT[2])
        polys.append(([(pts[i][0], pts[i][1]) for i in idx], tuple(min(1, c*lum) for c in col)))
    depth = sum(p[2] for p in pts)/8
    return depth, polys

def punto(ctx, x, y, r, look, blink=1.0, happy=False):
    ctx.save()
    ctx.set_source_rgba(0, 0, 0, .25); ctx.scale(1, .25); ctx.arc(x, (y+r+10)/.25, r*.9, 0, 6.283); ctx.fill(); ctx.restore()
    ctx.set_source_rgb(*E); ctx.arc(x, y, r, 0, 6.283); ctx.fill()
    for dx in (-.24, .24):
        ex, ey = x + dx*r + look[0]*r*.12, y - .08*r + look[1]*r*.12
        ctx.set_source_rgb(*INK)
        if happy:
            ctx.set_line_width(r*.09); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.move_to(ex-r*.1, ey+r*.03); ctx.curve_to(ex-r*.05, ey-r*.1, ex+r*.05, ey-r*.1, ex+r*.1, ey+r*.03); ctx.stroke()
        else:
            ctx.save(); ctx.translate(ex, ey); ctx.scale(1, 1.6*blink); ctx.arc(0, 0, r*.075, 0, 6.283); ctx.restore(); ctx.fill()

SKY_DAY_T, SKY_DAY_B = hx('#A9D0E3'), hx('#EEF3F2')
SKY_RAIN_T, SKY_RAIN_B = hx('#8E9EA6'), hx('#C9D2D5')
SAND, GRASS = hx('#E9D9B5'), hx('#CBD9C1')
CONF = [E, GOLD, CIELO, SAGE, PAPEL, E800]
T_END = 25.2

def wx(t):
    """Peso de cada clima en el instante t: noche, sol, lluvia."""
    day = prog(t, 6.3, 7.6) * (1 - prog(t, 11.2, 12.2)) + prog(t, 15.6, 16.8) * (1 - prog(t, T_END-.4, T_END))
    rain = prog(t, 11.2, 12.2) * (1 - prog(t, 15.6, 16.8))
    night = max(0, 1 - day - rain)
    return night, day, rain

def temp(t):
    if t < 6.3: return 2
    if t < 11.4: return round(2 + 29*eout(prog(t, 6.4, 8.6)))
    if t < 15.8: return round(31 - 15*eout(prog(t, 11.6, 13.0)))
    return round(16 + 12*eout(prog(t, 16.0, 17.6)))

def sky(ctx, t):
    night, day, rain = wx(t)
    top = tuple(hx('#1F1813')[i]*night + SKY_DAY_T[i]*day + SKY_RAIN_T[i]*rain for i in range(3))
    bot = tuple(hx('#3A2E25')[i]*night + SKY_DAY_B[i]*day + SKY_RAIN_B[i]*rain for i in range(3))
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *top); g.add_color_stop_rgb(1, *bot)
    ctx.set_source(g); ctx.paint()
    return night, day, rain

def pix_disc(ctx, cx, cy, r, col, a=1, q=18):
    ctx.set_source_rgba(*col, a)
    for x in range(-int(r), int(r)+1, q):
        for y in range(-int(r), int(r)+1, q):
            if x*x + y*y <= r*r: ctx.rectangle(cx+x, cy+y, q-2, q-2)
    ctx.fill()

def sun(ctx, t, k):
    if k <= 0: return
    cx, cy = 850, 700
    glow = cairo.RadialGradient(cx, cy, 0, cx, cy, 320); glow.add_color_stop_rgba(0, *GOLD, .45*k); glow.add_color_stop_rgba(1, *GOLD, 0)
    ctx.set_source(glow); ctx.paint()
    pix_disc(ctx, cx, cy, 92*eback(clamp(k)), GOLD, k)
    for n in range(12):
        a = n/12*6.283 + t*.6
        for d in (140, 172):
            ctx.set_source_rgba(*GOLD, k*(.9 if d == 140 else .5))
            ctx.rectangle(round((cx + math.cos(a)*d)/8)*8, round((cy + math.sin(a)*d)/8)*8, 16, 16); ctx.fill()

def clouds(ctx, t, k):
    if k <= 0: return
    R = random.Random(9)
    for c in range(5):
        x0 = -400 + ((c*290 + t*90) % 1700); y0 = 640 + R.random()*300; sz = .8 + R.random()*.6
        for b in range(9):
            bx = x0 + R.uniform(-130, 130)*sz; by = y0 + R.uniform(-40, 50)*sz
            col = mixc(PAPEL, hx('#7E8A90'), R.random()*.6)
            pix_disc(ctx, bx, by, 70*sz, col, .92*k, 16)

def rainbow(ctx, t, k):
    if k <= 0: return
    cx, cy = 540, 1330
    bands = [(560, E), (520, GOLD), (480, SAGE), (440, CIELO)]
    lim = math.pi * eout(k)
    for r, col in bands:
        ctx.set_source_rgba(*col, .85)
        n = int(r*math.pi/20)
        for j in range(n):
            a = math.pi + j/n*math.pi
            if a - math.pi > lim: break
            for rr in (r, r-20):
                ctx.rectangle(round((cx + math.cos(a)*rr)/10)*10, round((cy + math.sin(a)*rr)/10)*10, 18, 18)
        ctx.fill()

def thermo(ctx, t, k):
    if k <= 0: return
    x, y0, y1 = 80, 640, 1080
    ctx.set_source_rgba(*PAPEL, k); ctx.rectangle(x-6, y0-6, 72, y1-y0+12); ctx.fill()
    ctx.set_source_rgba(*INK, k); ctx.set_line_width(5); ctx.rectangle(x-6, y0-6, 72, y1-y0+12); ctx.stroke()
    pix_disc(ctx, x+30, y1+60, 62, PAPEL, k, 14)
    T = temp(t); h = (y1-y0)*clamp((T+2)/36)
    col = mixc(CIELO, E, clamp((T-5)/20))
    ctx.set_source_rgba(*col, k)
    for yy in range(int(y1 - h), y1, 16): ctx.rectangle(x+6, yy, 48, 14)
    ctx.fill(); pix_disc(ctx, x+30, y1+60, 48, col, k, 14)

def rain_streaks(ctx, t, k):
    if k <= 0: return
    R = random.Random(4)
    ctx.set_source_rgba(*hx('#E6F0F4'), .75*k)
    for i in range(170):
        x0, y0, z = R.random()*W*1.2, R.random()*H, R.random()
        y = (y0 + t*(1500 + 900*z)) % (H+80) - 40; x = (x0 - (y/ H)*180) % (W+100) - 50
        ctx.rectangle(round(x/4)*4, round(y/4)*4, 4 + 3*z, 22 + 26*z)
    ctx.fill()

def particles(ctx, t, lo, hi, night, rain):
    snow_k = night if t < 7 else (prog(t, T_END, T_END+.8))
    conf_k = prog(t, 6.3, 6.9) * (1 - prog(t, 10.4, 11.4))
    for idx, (x0, y0, z, ph, blue) in enumerate(SNOW):
        if not (lo <= z < hi): continue
        s = 3 + 8*z; sp = 60 + 240*z
        x = (x0 + 30*math.sin(t*1.2 + ph) + 40*z*t) % W
        y = (y0 + sp*t) % (H+40) - 20
        if snow_k > 0.01:
            ctx.set_source_rgba(*(CIELO if blue else PAPEL), (.25 + .6*z)*snow_k)
            ctx.rectangle(round(x/4)*4, round(y/4)*4, s, s); ctx.fill()
        if conf_k > 0.01:
            yc = (y0 - (120 + 200*z)*(t-6.3)) % (H+40) - 20; xc = (x0 + 60*math.sin(t*2 + ph)) % W
            ctx.save(); ctx.translate(round(xc/6)*6, round(yc/6)*6); ctx.rotate(t*3 + ph)
            ctx.set_source_rgba(*CONF[idx % 6], conf_k*(.55 + .4*z)); ctx.rectangle(-s*.7, -s*.3, s*1.4, s*.6); ctx.fill(); ctx.restore()

def punto2(ctx, x, y, r, look, mood='ok', blink=1.0):
    ctx.save(); ctx.set_source_rgba(0, 0, 0, .22); ctx.scale(1, .25); ctx.arc(x, (y+r+12)/.25, r*.85, 0, 6.283); ctx.fill(); ctx.restore()
    ctx.set_source_rgb(*E); ctx.arc(x, y, r, 0, 6.283); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, .18); ctx.arc(x - r*.35, y - r*.4, r*.28, 0, 6.283); ctx.fill()
    ox, oy = look[0]*r*.1, look[1]*r*.1
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    if mood == 'shades':
        for dx in (-1, 1):
            cx0 = x + dx*r*.3 + ox*.5; cy0 = y - r*.12
            ctx.set_source_rgb(*INK); ctx.save(); ctx.translate(cx0, cy0); ctx.scale(1, .78); ctx.arc(0, 0, r*.25, 0, 6.283); ctx.restore(); ctx.fill()
            ctx.set_source_rgba(1, 1, 1, .55); ctx.set_line_width(r*.05); ctx.arc(cx0, cy0, r*.15, 3.6, 4.4); ctx.stroke()
        ctx.set_source_rgb(*INK); ctx.set_line_width(r*.07); ctx.move_to(x - r*.07, y - r*.16); ctx.line_to(x + r*.07, y - r*.16); ctx.stroke()
        ctx.move_to(x - r*.55, y - r*.18); ctx.line_to(x - r*.92, y - r*.3); ctx.move_to(x + r*.55, y - r*.18); ctx.line_to(x + r*.92, y - r*.3); ctx.stroke()
        ctx.set_line_width(r*.08); ctx.move_to(x - r*.24, y + r*.26); ctx.curve_to(x - r*.1, y + r*.44, x + r*.1, y + r*.44, x + r*.24, y + r*.26); ctx.stroke()
        return
    for dx in (-1, 1):
        ex, ey = x + dx*r*.28 + ox, y - r*.12 + oy
        ctx.set_source_rgb(*INK)
        if mood == 'happy':
            ctx.set_line_width(r*.1); ctx.move_to(ex - r*.13, ey + r*.05); ctx.curve_to(ex - r*.06, ey - r*.13, ex + r*.06, ey - r*.13, ex + r*.13, ey + r*.05); ctx.stroke()
        else:
            rr = r*(.12 if mood == 'surprised' else .1)
            ctx.save(); ctx.translate(ex, ey); ctx.scale(1, 1.45*blink); ctx.arc(0, 0, rr, 0, 6.283); ctx.restore(); ctx.fill()
            if blink > .5: ctx.set_source_rgb(1, 1, 1); ctx.arc(ex + rr*.35, ey - rr*.55, rr*.35, 0, 6.283); ctx.fill()
    ctx.set_source_rgb(*INK); ctx.set_line_width(r*.08)
    if mood == 'surprised':
        ctx.save(); ctx.translate(x + ox*.6, y + r*.32); ctx.scale(1, 1.3); ctx.arc(0, 0, r*.09, 0, 6.283); ctx.restore(); ctx.fill()
    elif mood == 'happy':
        ctx.move_to(x - r*.2, y + r*.22); ctx.curve_to(x - r*.08, y + r*.4, x + r*.08, y + r*.4, x + r*.2, y + r*.22); ctx.close_path(); ctx.fill()
    else:
        ctx.move_to(x - r*.13 + ox*.6, y + r*.27); ctx.curve_to(x - r*.04, y + r*.34, x + r*.04, y + r*.34, x + r*.13 + ox*.6, y + r*.27); ctx.stroke()

def accessories(ctx, px, py, r, t):
    # bufanda (noche), lentes (sol), paraguas (lluvia), gorro (cierre)
    night, day, rain = wx(t)
    if t < 6.6 or t > T_END:
        ctx.set_source_rgb(*E800); ctx.rectangle(px - r*.6, py + r*.62, r*1.2, r*.17); ctx.fill()
        ctx.rectangle(px + r*.24, py + r*.7, r*.16, r*.36); ctx.fill()
    if rain > .05:
        k = rain; hx0, hy0 = px - r*.2, py - r*1.0
        ctx.set_source_rgba(*INK, k); ctx.set_line_width(8); ctx.move_to(hx0, hy0 - r*1.05); ctx.line_to(hx0, py - r*.2); ctx.stroke()
        ctx.set_source_rgba(*E, k)
        ctx.arc(hx0, hy0 - r*.9, r*1.25, math.pi, 2*math.pi); ctx.close_path(); ctx.fill()
        ctx.set_source_rgba(*E800, k)
        for j in range(5): ctx.arc(hx0 - r*1.0 + j*r*.5, hy0 - r*.9, r*.25, 0, math.pi); ctx.fill()
    if t > T_END:
        ctx.set_source_rgb(*E800); ctx.move_to(px - r*.75, py - r*.62); ctx.curve_to(px - r*.2, py - r*1.6, px + r*.6, py - r*1.7, px + r*1.0, py - r*1.05); ctx.line_to(px + r*.72, py - r*.62); ctx.close_path(); ctx.fill()
        ctx.set_source_rgb(*PAPEL); ctx.rectangle(px - r*.85, py - r*.74, r*1.7, r*.22); ctx.fill()
        pix_disc(ctx, px + r*1.02, py - r*1.05, r*.2, PAPEL, 1, 8)

def cat_full(ctx, x, y, k, t):
    if k <= 0: return
    j = eback(k); yy = y - 18*j
    gray, dark = hx('#7B7068'), hx('#5E554E')
    # cola
    ctx.set_source_rgb(*dark); ctx.set_line_width(14); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    sw = 14*math.sin(t*4)
    ctx.move_to(x + 46, yy - 10); ctx.curve_to(x + 100, yy - 20, x + 96 + sw, yy - 90, x + 70 + sw, yy - 110); ctx.stroke()
    # cuerpo
    ctx.set_source_rgb(*gray); ctx.save(); ctx.translate(x, yy - 40*j); ctx.scale(1, 1.05); ctx.arc(0, 0, 56*j, 0, 6.283); ctx.restore(); ctx.fill()
    hy = yy - 112*j
    ctx.move_to(x - 48, hy - 8); ctx.line_to(x - 38, hy - 66); ctx.line_to(x - 10, hy - 36); ctx.close_path(); ctx.fill()
    ctx.move_to(x + 48, hy - 8); ctx.line_to(x + 38, hy - 66); ctx.line_to(x + 10, hy - 36); ctx.close_path(); ctx.fill()
    ctx.arc(x, hy, 50*j, 0, 6.283); ctx.fill()
    ctx.set_source_rgb(*hx('#E9B9A0')); ctx.move_to(x - 36, hy - 18); ctx.line_to(x - 33, hy - 52); ctx.line_to(x - 18, hy - 32); ctx.close_path(); ctx.fill()
    ctx.move_to(x + 36, hy - 18); ctx.line_to(x + 33, hy - 52); ctx.line_to(x + 18, hy - 32); ctx.close_path(); ctx.fill()
    blink = .15 if (t % 2.6) < .1 else 1
    for dx in (-18, 18):
        ctx.set_source_rgb(*GOLD); ctx.save(); ctx.translate(x + dx, hy - 4); ctx.scale(1, blink); ctx.arc(0, 0, 10, 0, 6.283); ctx.restore(); ctx.fill()
        if blink > .5: ctx.set_source_rgb(*INK); ctx.save(); ctx.translate(x + dx + 1, hy - 4); ctx.scale(.45, 1); ctx.arc(0, 0, 8, 0, 6.283); ctx.restore(); ctx.fill()
    ctx.set_source_rgb(*hx('#E9B9A0')); ctx.move_to(x - 6, hy + 10); ctx.line_to(x + 6, hy + 10); ctx.line_to(x, hy + 17); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(*PAPEL, .8); ctx.set_line_width(2.5)
    for sgn in (-1, 1):
        for dy in (-2, 6): ctx.move_to(x + sgn*14, hy + 14 + dy*.3); ctx.line_to(x + sgn*52, hy + 10 + dy); ctx.stroke()

def cat_pop(ctx, x, y, k, t):
    if k <= 0: return
    yy = y - 70*eback(k)
    ctx.set_source_rgb(*hx('#6E645B'))
    ctx.move_to(x-38, yy-12); ctx.line_to(x-30, yy-58); ctx.line_to(x-8, yy-30); ctx.close_path(); ctx.fill()
    ctx.move_to(x+38, yy-12); ctx.line_to(x+30, yy-58); ctx.line_to(x+8, yy-30); ctx.close_path(); ctx.fill()
    ctx.arc(x, yy, 42, 0, 6.283); ctx.fill()
    ctx.set_source_rgb(*E)
    for dx in (-15, 15): ctx.arc(x+dx, yy-4, 6, 0, 6.283); ctx.fill()

def label(d, xy, s, size, col, a, font='outfit', weight=600):
    if a <= 0: return
    f = ImageFont.truetype(f'{FONTS}/{"outfit-latin-wght-normal" if font=="outfit" else "manrope-latin-wght-normal" if font=="manrope" else "jetbrains-mono-latin-400-normal"}.ttf', size)
    try:
        if font != 'mono': f.set_variation_by_axes([weight])
    except Exception: pass
    d.text(xy, s, font=f, fill=tuple(int(c*255) for c in col) + (int(255*clamp(a)),))

PH = [(.3, 4.8, [('Nieva en Navidad…', 'L'), ('¿en Chile?', 'E')]),
      (6.8, 11.2, [('31 °C.', 'E'), ('Ahora sí es Chile.', 'L')]),
      (11.7, 15.6, [('Y a los cinco', 'L'), ('minutos…', 'L'), ('llueve.', 'E')]),
      (16.2, 20.3, [('Este año el clima', 'L'), ('no se decidió.', 'E')]),
      (20.5, T_END-.2, [('Nosotros sí:', 'L'), ('gracias por', 'E'), ('elegirnos.', 'E')])]

def text_layer(t, night):
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    ink = mixc(INK, PAPEL, night)
    a = prog(t, .2, .6)
    mono = ImageFont.truetype(f'{FONTS}/jetbrains-mono-latin-400-normal.ttf', 30)
    lab = 'PUNTO · NAVIDAD 2026'
    w = d.textlength(lab, font=mono) + 64
    d.rounded_rectangle((64, 100, 64+w, 164), 32, fill=(238, 110, 67, int(255*a)))
    d.text((96, 113), lab, font=mono, fill=(40, 31, 24, int(255*a)))
    if t < T_END:
        for a0, b0, lines in PH:
            for i, (s, c) in enumerate(lines):
                k = min(eout(prog(t, a0 + i*.12, a0 + i*.12 + .4)), 1 - prog(t, b0-.25, b0))
                if k <= 0: continue
                label(d, (64, 230 + i*100 + 18*(1-k)), s, 88, E if c == 'E' else ink, k)
        if t < 6.0 and t > 4.3:
            pass
    else:
        k1, k2, k3 = [eout(prog(t, T_END + x, T_END + x + .5)) for x in (.4, 1.2, 2.2)]
        label(d, (64, 250 + 20*(1-k1)), 'Feliz Navidad', 120, PAPEL, k1)
        label(d, (64, 400 + 20*(1-k2)), 'y un 2027', 88, E, k2)
        label(d, (64, 496 + 20*(1-k2)), 'con buen clima.', 88, E, k2)
        label(d, (64, 1700), 'Equipo Interforma', 40, PAPEL, k3, 'manrope', 700)
        label(d, (64, 1764), 'interforma.digital', 30, E, k3, 'mono')
    return img

def frame(t):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(surf)
    night, day, rain = sky(ctx, t)
    out = prog(t, T_END, T_END+.6)
    ang = .55 + .38*t
    sc = 56*(0.92 + .1*eout(prog(t, 0, 6))) * (1 - .12*eout(out))
    cx, cy = 540, 1470 + 60*eout(out)
    glow = cairo.RadialGradient(cx, cy-380, 0, cx, cy-380, 640)
    glow.add_color_stop_rgba(0, *E, (.22*prog(t, 1.0, 3.5) + .05)*night); glow.add_color_stop_rgba(1, *E, 0)
    ctx.set_source(glow); ctx.paint()
    sun(ctx, t, day * (1 - rain))
    rainbow(ctx, t, prog(t, 16.6, 18.4) * (1 - prog(t, T_END-.4, T_END)))
    clouds(ctx, t, rain)
    particles(ctx, t, 0, .45, night, rain)
    melt = prog(t, 6.8, 8.8) * (1 - prog(t, T_END, T_END+.6))
    sway = prog(t, 11.8, 12.6) * (1 - prog(t, 15.2, 15.8))
    items = []
    for (i, k) in GROUND:
        dd = math.sqrt(i*i + k*k)/7
        m = clamp((melt*1.4 - dd*.4))
        base = PAPEL if (i+k) % 2 else mixc(PAPEL, CIELO, .25)
        items.append(cube_polys((i, -.75, k), 1, mixc(base, GRASS if (i+k) % 3 else SAND, m), ang, cx, cy, sc))
    for v in VOX:
        i, y, k, col, kind, t0, (ox, oy, oz, sp) = v
        u = prog(t, t0, t0+.95)
        if u <= 0: continue
        e = eback(u)
        wob = sway * .045 * y * math.sin(t*7 + y*.5)
        pos = (ox + (i-ox)*e + wob, oy + (y-oy)*e, oz + (k-oz)*e)
        c = mixc(PAPEL, col, eout(prog(t, t0+.3, t0+.95)))
        if rain > .3 and kind == 'hoja': c = mixc(c, CIELO, .12*rain)
        items.append(cube_polys(pos, (.35 + .65*eout(u))*.96, c, ang, cx, cy, sc, spin=sp*(1-eout(u))))
    st = prog(t, 4.6, 5.1)
    if st > 0:
        (i, y, k) = STAR[0]
        pos = (sway*.6*math.sin(t*7), 15.5 + (y-15.5)*eback(st) + 6*(1-st), k)
        items.append(cube_polys(pos, 1.7*eout(st), GOLD, ang, cx, cy, sc, spin=.785 + 2*(1-st) + .9*max(0, t-5.0)))
    items.sort(key=lambda it: it[0])
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    for _, polys in items:
        for pts, col in polys:
            ctx.move_to(*pts[0])
            for p in pts[1:]: ctx.line_to(*p)
            ctx.close_path(); ctx.set_source_rgb(*col); ctx.fill_preserve()
            ctx.set_source_rgba(*INK, .35); ctx.set_line_width(1.2); ctx.stroke()
    # regalo al frente (no gira con el árbol) y el gato que sale de él
    gk = eback(prog(t, 2.4, 3.0))
    if gk > 0:
        A0 = .2; gc = (-4.6, .1, 6.2)
        lu = eout(prog(t, 18.6, 19.2))
        lid_pos = (gc[0] - 2.4*lu, gc[1] + 1.0 + 2.2*math.sin(math.pi*lu) - .9*lu, gc[2] + .6*lu)
        gift = [cube_polys(gc, 1.8*gk, E, A0, cx, cy, sc), cube_polys(lid_pos, 1.95*gk if lu < 1 else 1.6*gk, GOLD, A0, cx, cy, sc, spin=1.6*lu)]
        def drawp(polys):
            for pts, col in polys:
                ctx.move_to(*pts[0])
                for p in pts[1:]: ctx.line_to(*p)
                ctx.close_path(); ctx.set_source_rgb(*col); ctx.fill_preserve(); ctx.set_source_rgba(*INK, .35); ctx.set_line_width(1.2); ctx.stroke()
        drawp(gift[1][1]); drawp(gift[0][1])
        gx, gy, _ = project((gc[0], gc[1]+.9, gc[2]), A0, cx, cy, sc)
        cat_full(ctx, gx, gy, prog(t, 18.9, 19.5), t)
    # destello de la estrella (al ponerla y en el cierre)
    sx, sy, _ = project((0, 14.0, 0), ang, cx, cy, sc)
    for t0 in (5.0, T_END + .3):
        if t > t0 and t < t0 + 1.2:
            k = prog(t, t0, t0+1.2)
            for n in range(22):
                a = n/22*6.283 + n*.3; rr = 30 + 260*eout(k)*(0.6 + .4*((n*37) % 10)/10); s = 14*(1-k) + 4
                ctx.set_source_rgba(*(GOLD if n % 2 else PAPEL), 1-k); ctx.rectangle(round((sx + math.cos(a)*rr)/6)*6, round((sy + math.sin(a)*rr)/6)*6, s, s); ctx.fill()
    if t > 5.0:
        halo = cairo.RadialGradient(sx, sy, 0, sx, sy, 170); halo.add_color_stop_rgba(0, *GOLD, .5*(.4 + .6*max(night, out))); halo.add_color_stop_rgba(1, *GOLD, 0)
        ctx.set_source(halo); ctx.paint()
    thermo(ctx, t, prog(t, 6.2, 6.8) * (1 - prog(t, T_END-.4, T_END)))
    # Punto
    if t > 3.8:
        u = prog(t, 3.8, 4.4); hop = prog(t, 4.4, 4.9)
        px = 905 - 30*eout(u); py = 2050 + (1650-2050)*eback(u) - 200*math.sin(math.pi*hop)
        jump2 = prog(t, 6.9, 7.4); py -= 120*math.sin(math.pi*jump2)
        jump3 = prog(t, 17.0, 17.5); py -= 120*math.sin(math.pi*jump3)
        if t > T_END: py -= 90*abs(math.sin((t-T_END)*5))*(1 - prog(t, T_END+2, T_END+3))
        look = (-.9, -.9) if t < 5.2 else (-.7, -.3) if rain > .3 else (-.4, -.5)
        blink = .15 if 2.0 < (t % 2.2) < 2.08 else 1
        happy = (5.1 < t < 6.4) or (7.0 < t < 8.2) or (17.0 < t < 18.4) or t > 19.5
        if 12.0 < t < 13.0: look = (0, -1)
        night_, day_, rain_ = wx(t)
        mood = 'happy' if happy else 'ok'
        if day_ > .5 and t < T_END and not (12.0 < t < 13.0): mood = 'shades'
        if 11.9 < t < 13.0 or 3.9 < t < 4.5: mood = 'surprised'
        if t > T_END: mood = 'happy'
        punto2(ctx, px, py, 92, look, mood, blink)
        accessories(ctx, px, py, 92, t)
    rain_streaks(ctx, t, rain)
    particles(ctx, t, .45, 1.01, night, rain)
    arr = np.ndarray((H, W, 4), np.uint8, surf.get_data())[:, :, [2, 1, 0, 3]].copy()
    img = Image.fromarray(arr, 'RGBA'); img.alpha_composite(text_layer(t, max(night, out)))
    return img.convert('RGB')

if __name__ == '__main__':
    only = [float(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else None
    ts = only if only else [i/FPS for i in range(int(DUR*FPS))]
    for n, t in enumerate(ts):
        frame(t).save(f'{OUT}/f{n:05d}.jpg', quality=92)
    print('ok', len(ts))
