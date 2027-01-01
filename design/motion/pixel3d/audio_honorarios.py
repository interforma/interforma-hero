"""Música original del reel «Punto explica · Boletas de honorarios: desde hoy se retiene 16%» (27 s): vals de
mañana en 3/4 a 150 bpm con arpa pulsada (Karplus-Strong), flauta suave con vibrato y contrabajo en el tiempo fuerte.
Intro con clics de vóxeles y teclas que aparecen → «bip» de cada tecla que se presiona y campanita cuando cambia
el número (15,25% → 16% → $160.000 → 17% → 16%) → el gato pisa dos teclas (dos «bips» y maullido) → «pop» de
tarjetas → acorde alegre cuando Fer tiene su planilla al día → cierre con arpegio de arpa y campanitas.
Uso: python3 audio_honorarios.py  (escribe audio_honorarios.wav; se normaliza a -14 LUFS al codificar)."""
import sys, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
sys.argv = [sys.argv[0], '/tmp/_hon_unused']
import honorarios_reel as R
SR = 48000; DUR = R.DUR; NS = int(SR*DUR); L = np.zeros(NS); Rr = np.zeros(NS); rng = np.random.default_rng(101)
def hz(m): return 440*2**((m - 69)/12)
def put(s, t0, pan=0.0, g=1.0):
    i = int(t0*SR); n = min(len(s), NS - i)
    if n > 0 and i >= 0: L[i:i+n] += g*s[:n]*(1 - pan)/2; Rr[i:i+n] += g*s[:n]*(1 + pan)/2
def lp(x, f, o=2): return sosfilt(butter(o, f, fs=SR, output='sos'), x)
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], btype='band', fs=SR, output='sos'), x)
def noise(d, lo, hi, a, dec=8):
    n = int(d*SR); x = bp(rng.standard_normal(n), lo, hi); return a*x/np.max(np.abs(x))*np.exp(-np.linspace(0, dec, n))
_H = {}
def harp(m, d, a):
    """Cuerda pulsada (Karplus-Strong) con cuerpo suave."""
    key = (m, round(d, 2))
    if key not in _H:
        n = int(d*SR); p = max(2, int(SR/hz(m))); buf = rng.uniform(-1, 1, p); buf = lp(buf, 3000, 1)
        out = np.zeros(n); dec = .996 if m < 60 else .994
        for i in range(n):
            j = i % p; out[i] = buf[j]; buf[j] = dec*.5*(buf[j] + buf[(j + 1) % p])
        out *= np.minimum(1, (d - np.arange(n)/SR)/.05)
        _H[key] = lp(out, 4500)/np.max(np.abs(out) + 1e-9)
    return a*_H[key]
def flute(m, d, a):
    t = np.arange(int(d*SR))/SR; f = hz(m)*(1 + .004*np.sin(2*np.pi*5.2*t)*np.minimum(1, t/.25))
    ph = 2*np.pi*np.cumsum(f)/SR
    s = np.sin(ph) + .22*np.sin(2*ph) + .06*np.sin(3*ph) + .05*lp(rng.standard_normal(len(t)), 3000)
    env = np.minimum(1, t/.07)*np.minimum(1, (d - t)/.12)
    return a*s*env
def bass(m, d, a):
    t = np.arange(int(d*SR))/SR; f = hz(m)
    s = np.sin(2*np.pi*f*t) + .3*np.sin(2*np.pi*2*f*t)*np.exp(-t*8)
    return a*lp(s, 700)*np.minimum(1, t/.008)*np.exp(-t*2.6)*np.minimum(1, (d - t)/.03)
def bell(t0, m, a=.2, d=2.0, pan=0.0):
    t = np.arange(int(d*SR))/SR; f = hz(m)
    s = sum(w*np.sin(2*np.pi*f*r*t)*np.exp(-t*k) for r, w, k in ((1, 1, 2.4), (2.76, .45, 4), (5.4, .25, 7)))
    put(a*s*np.minimum(1, t/.002), t0, pan)
def beep(t0, f=1320, a=.06, pan=.0):
    t = np.arange(int(.09*SR))/SR; s = np.sign(np.sin(2*np.pi*f*t))*.5 + .5*np.sin(2*np.pi*f*t)
    put(a*lp(s, 5000)*np.minimum(1, t/.004)*np.minimum(1, (.09 - t)/.01), t0, pan)
    put(noise(.02, 2000, 8000, a*.6, 30), t0, pan)       # clic de la tecla
def pop(t0, a=.14, f=900, pan=0.0):
    t = np.arange(int(.09*SR))/SR; put(a*np.sin(2*np.pi*np.cumsum(f*(1 + 1.4*np.exp(-t*60)))/SR)*np.exp(-t*40), t0, pan)
def meow(t0, a=.05):
    t = np.arange(int(.38*SR))/SR; f = 520 + 380*np.sin(np.pi*t/.38)**1.5
    s = np.sin(2*np.pi*np.cumsum(f)/SR) + .4*np.sin(2*np.pi*np.cumsum(2*f)/SR)
    put(a*bp(s, 300, 3000)*np.sin(np.pi*t/.38), t0, .3)

B = 60/150
# vals en Sol: G  Em  C  D  (un compás de 3 tiempos cada acorde)
PROG = [(43, [59, 62, 67]), (40, [59, 64, 67]), (36, [60, 64, 67]), (38, [57, 62, 66])]
MEL = [(74, 2), (71, 1), (72, 2), (76, 1), (74, 3), (71, 2), (67, 1),
       (72, 2), (69, 1), (71, 2), (74, 1), (72, 3), (69, 3)]
def waltz(t0, t1, mel=True, a=1.0, flute_on=True):
    n = 0
    while True:
        x = t0 + n*B
        if x >= t1: break
        bar = (n // 3) % 4; beat = n % 3; root, ch = PROG[bar]
        if beat == 0: put(bass(root, B*2.6, .32*a), x, -.1); put(harp(root + 12, B*2.5, .16*a), x, -.35)
        else:
            for k, m in enumerate(ch): put(harp(m + (12 if beat == 2 and k == 2 else 0), B*1.6, .075*a), x + k*.012, -.2 + k*.2)
        n += 1
    if mel and flute_on:
        x = t0; i = 0
        while x < t1 - .2:
            m, d = MEL[i % len(MEL)]; dd = min(d*B, t1 - x)
            put(flute(m, dd*.95, .07*a), x, .25); x += d*B; i += 1

# intro: vóxeles que llegan y teclas que aparecen
for v in R.BODY[::5]:
    put(noise(.03, 2500, 9000, .022 + .02*rng.random(), 20), v[2] + .9 + rng.random()*.03, rng.uniform(-.6, .6))
for idx in range(len(R.KEYS)): pop(1.9 + idx*.035 + .1, .035, 700 + 40*idx, rng.uniform(-.4, .4))
waltz(.2, 3.4, mel=False, a=.75)
meow(2.8, .04)
waltz(3.4, R.T_OUT, a=1.0)
# teclas presionadas y cambios de número
for s, ts in R.PRESS.items():
    for t0 in ts: beep(t0 + .05, 1320 if s != '=' else 990, .06, -.1)
for tc, m in ((R.T_PCT, 88), (R.T_AMT, 91), (R.T_PAW + .2, 93), (R.T_BACK, 88)):
    bell(tc, m, .09, 1.2, .1); bell(tc + .07, m + 7, .05, 1.0, -.1)
meow(R.T_PAW + .45, .05)
for t0 in R.T_CARDS: pop(t0, .15, 900); put(harp(79, .6, .06), t0 + .05, .3)
pop(8.9, .1, 1200, .5)
for k, m in enumerate([67, 71, 74, 79]): put(harp(m, 1.2, .1), R.T_HAPPY + .05 + k*.08, (k - 2)/4)
bell(R.T_HAPPY + .35, 91, .07, 1.2, .4)
# cierre: arpegio de arpa y campanitas
for k, m in enumerate([43, 55, 59, 62, 67, 71, 74, 79]): put(harp(m, 4.5, .11), R.T_OUT + .1 + k*.07, -.35 + k*.1)
put(flute(74, 2.2, .06), R.T_OUT + 1.0, .2); put(flute(79, 2.4, .05), R.T_OUT + 3.0, .2)
for k, m in enumerate([86, 91, 95, 98]): bell(R.T_OUT + 2.8 + k*.18, m, .04, 1.6)
meow(R.T_OUT + 1.0, .04)
mix = np.stack([L, Rr], 1); fade = np.ones(NS); fl = int(1.2*SR); fade[-fl:] = np.linspace(1, 0, fl); mix *= fade[:, None]
mix /= np.max(np.abs(mix))*1.12
wavfile.write('audio_honorarios.wav', SR, (mix*32767).astype(np.int16)); print('ok')
