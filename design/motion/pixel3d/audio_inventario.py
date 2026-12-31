"""Música original del reel «El barrio de Punto · Ep. 06: Doña Rosa y el inventario del 31» (27 s): piano
ragtime de almacén (stride a 112 bpm, afinación «honky-tonk» levemente desafinada) con contrabajo y wood-block.
Intro con clics de vóxeles → lápiz que raya el cuaderno → el gato bota la caja (silbido que baja y golpe) →
burbujas de Punto pensando → barrido de la estantería con un «ping» por cada visto → «pop» de tarjetas →
caja registradora cuando Doña Rosa llega a la cena → acorde de cierre y campanitas.
Uso: python3 audio_inventario.py  (escribe audio_inventario.wav; se normaliza a -14 LUFS al codificar)."""
import sys, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
sys.argv = [sys.argv[0], '/tmp/_inv_unused']
import inventario_reel as R
SR = 48000; DUR = R.DUR; NS = int(SR*DUR); L = np.zeros(NS); Rr = np.zeros(NS); rng = np.random.default_rng(3112)
def hz(m): return 440*2**((m - 69)/12)
def put(s, t0, pan=0.0, g=1.0):
    i = int(t0*SR); n = min(len(s), NS - i)
    if n > 0 and i >= 0: L[i:i+n] += g*s[:n]*(1 - pan)/2; Rr[i:i+n] += g*s[:n]*(1 + pan)/2
def lp(x, f, o=2): return sosfilt(butter(o, f, fs=SR, output='sos'), x)
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], btype='band', fs=SR, output='sos'), x)
def noise(d, lo, hi, a, dec=8):
    n = int(d*SR); x = bp(rng.standard_normal(n), lo, hi); return a*x/np.max(np.abs(x))*np.exp(-np.linspace(0, dec, n))
_P = {}
def piano(m, d, a):
    key = (m, round(d, 2))
    if key not in _P:
        t = np.arange(int(d*SR))/SR; f = hz(m); s = np.zeros_like(t)
        for det in (-1.6, 1.6):           # dos cuerdas un poco desafinadas: honky-tonk
            ff = f*2**(det/1200)
            s += sum(w*np.sin(2*np.pi*ff*h*t)*np.exp(-t*(2.2 + 1.6*h)) for h, w in ((1, 1), (2, .5), (3, .28), (4, .14), (5, .07)))
        s *= np.minimum(1, t/.003)*np.minimum(1, (d - t)/.03)
        _P[key] = lp(s, 5200)/2
    return a*_P[key]
def bass(m, d, a):
    t = np.arange(int(d*SR))/SR; f = hz(m)
    s = np.sin(2*np.pi*f*t) + .35*np.sin(2*np.pi*2*f*t)*np.exp(-t*10)
    return a*lp(s, 900)*np.minimum(1, t/.006)*np.exp(-t*3.2)*np.minimum(1, (d - t)/.02)
def wood(t0, a=.08, f=1700, pan=.3):
    t = np.arange(int(.06*SR))/SR; put(a*np.sin(2*np.pi*f*t)*np.exp(-t*70), t0, pan)
def bell(t0, m, a=.2, d=2.0, pan=0.0):
    t = np.arange(int(d*SR))/SR; f = hz(m)
    s = sum(w*np.sin(2*np.pi*f*r*t)*np.exp(-t*k) for r, w, k in ((1, 1, 2.4), (2.76, .45, 4), (5.4, .25, 7)))
    put(a*s*np.minimum(1, t/.002), t0, pan)
def glide(t0, f0, f1, d, a, pan=0.0):
    t = np.arange(int(d*SR))/SR; f = f0*(f1/f0)**(t/d); put(a*np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*t/d), t0, pan)
def pop(t0, a=.14, f=900, pan=0.0):
    t = np.arange(int(.09*SR))/SR; put(a*np.sin(2*np.pi*np.cumsum(f*(1 + 1.4*np.exp(-t*60)))/SR)*np.exp(-t*40), t0, pan)
def thud(t0, a=.5):
    t = np.arange(int(.3*SR))/SR; put(a*np.sin(2*np.pi*np.cumsum(70 + 90*np.exp(-t*30))/SR)*np.exp(-t*14), t0, -.5)
    put(noise(.18, 200, 2500, a*.35, 12), t0, -.5)
def meow(t0, a=.05):
    t = np.arange(int(.38*SR))/SR; f = 520 + 380*np.sin(np.pi*t/.38)**1.5
    s = np.sin(2*np.pi*np.cumsum(f)/SR) + .4*np.sin(2*np.pi*np.cumsum(2*f)/SR)
    put(a*bp(s, 300, 3000)*np.sin(np.pi*t/.38), t0, .2)

B = 60/112
# progresión ragtime en Fa: F  D7  G7  C7 (un compás cada uno)
PROG = [(41, [57, 60, 65]), (38, [54, 57, 60, 62]), (43, [55, 59, 62, 65]), (36, [55, 58, 60, 64])]
MEL = [72, 69, 70, 72, 74, 72, 69, 65,  74, 72, 69, 66, 69, 72, 74, 72,  71, 74, 77, 74, 71, 67, 69, 71,  72, 70, 67, 64, 67, 70, 72, 0]
def rag(t0, t1, mel=True, a=1.0):
    n = 0
    while True:
        x = t0 + n*B/2
        if x >= t1: break
        bar = (n // 8) % 4; st = n % 8; root, ch = PROG[bar]
        if st in (0, 4): put(bass(root if st == 0 else root + 7, B*.9, .34*a), x); put(piano(root + 12, B*.8, .16*a), x, -.3)
        if st in (2, 6):
            for k, m in enumerate(ch): put(piano(m, B*.45, .09*a), x + k*.003, -.1 + k*.06)
        if st % 2 == 1: wood(x, .03*a, 1900, .4)
        if mel:
            m = MEL[(n % 32)]
            if m: put(piano(m, B*.55, .13*a), x + (.02 if st % 2 else 0), .2)
        n += 1

# intro: vóxeles que llegan
for v in R.STRUCT[::6]:
    put(noise(.03, 2500, 9000, .025 + .02*rng.random(), 20), v[3] + .9 + rng.random()*.03, rng.uniform(-.6, .6))
for it in R.ITEMS: pop(it[5] + .1, .06, 500 + 60*rng.random(), rng.uniform(-.4, .4))
rag(.2, 3.45, mel=False, a=.8)
meow(2.3, .045)
# lápiz que raya (Doña Rosa cuenta)
for k in range(16):
    put(noise(.07, 2500, 7000, .035, 10), 3.6 + k*.17 + .02*rng.random(), .55)
rag(3.45, R.T_PAW, a=.9)
# el gato bota la caja
put(noise(.22, 1500, 7000, .06, 9), R.T_PAW + .1, -.2)
glide(R.T_FALL, 1100, 260, R.T_LAND - R.T_FALL, .07, -.4)
thud(R.T_LAND, .55); glide(R.T_LAND + .05, 300, 800, .25, .05, -.6)        # Punto salta del susto
meow(R.T_LAND + .5, .05)
# piensa (silencio con el bajo solo)
for k in range(3): pop(7.85 + k*.33, .09, 700 + k*200, -.3)
n = 0
while 7.6 + n*B < 11.7:
    put(bass(41 if (n // 4) % 2 == 0 else 36, B*.9, .3), 7.6 + n*B); wood(7.6 + n*B + B/2, .03, 1500, .4); n += 1
# la caja vuelve y el barrido
glide(R.T_BACK, 300, 900, .6, .05, -.4)
t = np.arange(int((R.T_SCAN1 - R.T_SCAN0)*SR))/SR
put(.05*lp(rng.standard_normal(len(t)), 2000)*np.sin(np.pi*t/t[-1]), R.T_SCAN0, 0)
for n, it in enumerate(R.SCAN_ORDER):
    bell(R.scan_time(it[0]), [72, 74, 76, 77, 79, 81, 84][n % 7] + (12 if n >= 7 else 0), .05, .5, -.6 + 1.2*n/len(R.SCAN_ORDER))
rag(R.T_SCAN0, R.T_OUT, a=1.0)
for t0 in R.T_CARDS: pop(t0, .15, 900); put(piano(84, .3, .06), t0 + .05, .3)
pop(4.1, .1, 1200, .5)
# caja registradora
bell(R.T_HAPPY, 96, .12, 1.4, .5); bell(R.T_HAPPY + .04, 91, .08, 1.2, .5); put(noise(.12, 3000, 9000, .06, 12), R.T_HAPPY - .05, .5)
for k, m in enumerate([65, 69, 72, 77]): put(piano(m, .5, .09), R.T_HAPPY + .1 + k*.09, (k - 2)/4)
# cierre
for k, m in enumerate([41, 53, 57, 60, 64, 69]): put(piano(m, 5.0, .12), R.T_OUT + .1 + k*.03, -.3 + k*.1)
for k, m in enumerate([77, 81, 84, 89]): bell(R.T_OUT + 2.8 + k*.18, m, .045, 1.6)
meow(R.T_OUT + 1.0, .04)
mix = np.stack([L, Rr], 1); fade = np.ones(NS); fl = int(1.2*SR); fade[-fl:] = np.linspace(1, 0, fl); mix *= fade[:, None]
mix /= np.max(np.abs(mix))*1.12
wavfile.write('audio_inventario.wav', SR, (mix*32767).astype(np.int16)); print('ok')
