"""Prueba de estilo «píxeles 3D» para el reel de Navidad de Punto (5 s, 1080×1920, 30 fps).
Nieve de píxeles en tres profundidades que se arma como un árbol de vóxeles que gira;
Punto salta y pone la estrella. Uso: python3 pixel_navidad.py <carpeta_salida>"""
import math, os, sys, random
import numpy as np
import cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, DUR = 1080, 1920, 30, 5.0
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
for y in range(11):
    r = 5.2 - y*0.47
    if y < 2: r = 0.9 if y == 0 else r
    for i in range(-6, 7):
        for k in range(-6, 7):
            inside = lambda a, b, yy, rr: a*a+b*b <= rr*rr
            if y == 0:
                if abs(i) <= 0 and abs(k) <= 0: VOX.append([i, y, k, WOOD_D, 'tronco'])
                continue
            if not inside(i, k, y, r): continue
            edge = any(not inside(i+di, k+dk, y, r) for di, dk in ((1, 0), (-1, 0), (0, 1), (0, -1))) or y == 10 or not inside(i, k, y+1, 5.2-(y+1)*0.47)
            if not edge: continue
            u = rnd.random()
            col = E if u < .10 else GOLD if u < .15 else CIELO if u < .18 else [SAGE2, SAGE, SAGE_D][rnd.randrange(3)]
            VOX.append([i, y, k, col, 'hoja'])
GROUND = [(i, k) for i in range(-7, 8) for k in range(-7, 8) if i*i+k*k <= 46]
STAR = [(0, 12.3, 0)]   # la estrella es el cuadrado del isotipo, en dorado y girando
for v in VOX:
    v.append(1.0 + (v[1]/10)*1.7 + rnd.random()*.45)                    # inicio del vuelo
    v.append((rnd.uniform(-14, 14), rnd.uniform(16, 30), rnd.uniform(-8, 8), rnd.uniform(-3, 3)))  # origen y giro

# ---------- nieve de píxeles ----------
SNOW = [(rnd.random()*W, rnd.random()*H, rnd.random(), rnd.random()*6.28, rnd.random() < .2) for _ in range(460)]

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

def text_layer(t):
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    mono = ImageFont.truetype(f'{FONTS}/jetbrains-mono-latin-400-normal.ttf', 30)
    a = prog(t, .2, .6)
    if a > 0:
        lab = 'PRUEBA DE ESTILO · PÍXELES 3D'
        w = d.textlength(lab, font=mono) + 64
        d.rounded_rectangle((64, 100, 64+w, 164), 32, fill=(238, 110, 67, int(255*a)))
        d.text((96, 113), lab, font=mono, fill=(40, 31, 24, int(255*a)))
    for i, (s, col, t0) in enumerate([('Feliz', (242, 241, 238), 3.95), ('Navidad', (238, 110, 67), 4.15)]):
        k = eout(prog(t, t0, t0+.4))
        if k <= 0: continue
        f = ImageFont.truetype(f'{FONTS}/outfit-latin-wght-normal.ttf', 132)
        try: f.set_variation_by_axes([600])
        except Exception: pass
        d.text((64, 250 + i*130 + 24*(1-k)), s, font=f, fill=col + (int(255*k),))
    return img

def frame(t):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(surf)
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *hx('#1F1813')); g.add_color_stop_rgb(.6, *INK); g.add_color_stop_rgb(1, *hx('#3A2E25'))
    ctx.set_source(g); ctx.paint()
    ang = .55 + .42*t
    sc = 62*(0.93 + .08*eout(prog(t, 0, 5)))
    cx, cy = 540, 1440
    # halo detrás del árbol
    glow = cairo.RadialGradient(cx, cy-330, 0, cx, cy-330, 620)
    glow.add_color_stop_rgba(0, *E, .22*prog(t, 1.0, 3.5) + .05); glow.add_color_stop_rgba(1, *E, 0)
    ctx.set_source(glow); ctx.paint()
    def snow(layer_lo, layer_hi):
        for (x0, y0, z, ph, blue) in SNOW:
            if not (layer_lo <= z < layer_hi): continue
            s = 4 + 15*z; sp = 70 + 300*z
            x = (x0 + 30*math.sin(t*1.2 + ph) + 40*z*t) % W
            y = (y0 + sp*t) % (H+40) - 20
            gq = 6
            x, y = round(x/gq)*gq, round(y/gq)*gq
            a = .25 + .6*z
            ctx.set_source_rgba(*(CIELO if blue else PAPEL), a)
            ctx.rectangle(x, y, s, s); ctx.fill()
    snow(0, .45)                                                        # capa lejana, detrás del árbol
    # suelo de vóxeles nevado
    items = []
    for (i, k) in GROUND:
        items.append(cube_polys((i, -.75, k), 1, mixc(PAPEL, CIELO, .25 if (i+k) % 2 else 0), ang, cx, cy, sc))
    for v in VOX:
        i, y, k, col, kind, t0, (ox, oy, oz, sp) = v
        u = prog(t, t0, t0+.95)
        if u <= 0: continue
        e = eback(u)
        pos = (ox + (i-ox)*e, oy + (y-oy)*e, oz + (k-oz)*e)
        size = .35 + .65*eout(u)
        c = mixc(PAPEL, col, eout(prog(t, t0+.3, t0+.95)))
        items.append(cube_polys(pos, size*.96, c, ang, cx, cy, sc, spin=sp*(1-eout(u))))
    # estrella
    st = prog(t, 3.75, 4.25)
    if st > 0:
        for j, (i, y, k) in enumerate(STAR):
            uu = prog(t, 3.75 + j*.04, 4.2 + j*.04)
            if uu <= 0: continue
            pos = (i, 13.5 + (y-13.5)*eback(uu) + 6*(1-uu), k)
            items.append(cube_polys(pos, 1.7*eout(uu), GOLD, ang, cx, cy, sc, spin=.785 + 2*(1-uu) + .9*max(0, t-4.2)))
    items.sort(key=lambda it: it[0])
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    for _, polys in items:
        for pts, col in polys:
            ctx.move_to(*pts[0])
            for p in pts[1:]: ctx.line_to(*p)
            ctx.close_path()
            ctx.set_source_rgb(*col); ctx.fill_preserve()
            ctx.set_source_rgba(*INK, .35); ctx.set_line_width(1.2); ctx.stroke()
    # destello de la estrella
    if t > 4.15:
        sx, sy, _ = project((0, 12.3, 0), ang, cx, cy, sc)
        k = prog(t, 4.15, 5.0)
        for n in range(22):
            a = n/22*6.283 + n*.3
            rr = 30 + 260*eout(k)*(0.6 + .4*((n*37) % 10)/10)
            s = 14*(1-k) + 4
            ctx.set_source_rgba(*(GOLD if n % 2 else PAPEL), 1-k)
            ctx.rectangle(round((sx + math.cos(a)*rr)/6)*6, round((sy + math.sin(a)*rr)/6)*6, s, s); ctx.fill()
        halo = cairo.RadialGradient(sx, sy, 0, sx, sy, 160); halo.add_color_stop_rgba(0, *GOLD, .55*(1-k*.6)); halo.add_color_stop_rgba(1, *GOLD, 0)
        ctx.set_source(halo); ctx.paint()
    # Punto salta y pone la estrella
    if t > 2.9:
        u = prog(t, 2.9, 3.5); hop = prog(t, 3.55, 4.05)
        px = 930 - 40*eout(u); py = 2050 + (1620-2050)*eback(u) - 210*math.sin(math.pi*hop)
        look = (-.9, -.9) if t < 4.1 else (-.6, -.4)
        blink = .15 if 2.0 < (t % 2.2) < 2.08 else 1
        punto(ctx, px, py, 92, look, blink, happy=t > 4.25)
    snow(.45, 1.01)                                                     # capa cercana, delante
    arr = np.ndarray((H, W, 4), np.uint8, surf.get_data())[:, :, [2, 1, 0, 3]].copy()
    img = Image.fromarray(arr, 'RGBA')
    img.alpha_composite(text_layer(t))
    return img.convert('RGB')

if __name__ == '__main__':
    only = [float(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else None
    ts = only if only else [i/FPS for i in range(int(DUR*FPS))]
    for n, t in enumerate(ts):
        frame(t).save(f'{OUT}/f{n:05d}.jpg', quality=92)
    print('ok', len(ts))
