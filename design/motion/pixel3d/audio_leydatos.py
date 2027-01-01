"""Música original del reel «Punto explica · La ley de datos se movió» (27 s): funk liviano a 100 bpm con
clavinet pulsado (Karplus-Strong), bajo con ataque y batería seca. Intro con clics de vóxeles → hojas del
calendario que vuelan (un «fsst» por hoja y un silbido que sube) → campana al caer el 15 de octubre y entra
el groove → burbujas de Punto pensando → pasos con «pop» de tarjeta → acorde de cierre tipo Rhodes.
Uso: python3 audio_leydatos.py  (escribe audio_leydatos.wav; se normaliza a -14 LUFS al codificar)."""
import sys, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
sys.argv = [sys.argv[0], '/tmp/_ld_unused']
import leydatos_reel as R
SR = 48000; DUR = R.DUR; NS = int(SR*DUR); L = np.zeros(NS); Rr = np.zeros(NS); rng = np.random.default_rng(29)
def hz(m): return 440*2**((m - 69)/12)
def put(s, t0, pan=0.0, g=1.0):
    i = int(t0*SR); n = min(len(s), NS - i)
    if n > 0 and i >= 0: L[i:i+n] += g*s[:n]*(1 - pan)/2; Rr[i:i+n] += g*s[:n]*(1 + pan)/2
def env(n, a=.003, d=6.0): t = np.arange(n)/SR; return np.minimum(1, t/a)*np.exp(-t*d)
def lp(x, f, o=2): return sosfilt(butter(o, f, fs=SR, output='sos'), x)
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], btype='band', fs=SR, output='sos'), x)
def ks(m, d, a, bright=.5):
    """Cuerda pulsada (Karplus-Strong): base del clavinet."""
    p = int(SR/hz(m)); n = int(d*SR); buf = rng.uniform(-1, 1, p); out = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % p]; buf[i % p] = (buf[i % p]*bright + buf[(i + 1) % p]*(1 - bright))*.996
    out = out - lp(out, 300)            # le quita cuerpo: suena más «clav»
    return a*out*np.minimum(1, (d - np.arange(n)/SR)/.02)
_KS = {}
def clav(m, d, a):
    key = (m, round(d, 2))
    if key not in _KS: _KS[key] = ks(m, d, 1.0)
    return a*_KS[key]
def bass(m, d, a):
    t = np.arange(int(d*SR))/SR; f = hz(m)
    s = np.sin(2*np.pi*f*t) + .45*np.sin(2*np.pi*2*f*t)*np.exp(-t*18) + .2*np.sign(np.sin(2*np.pi*f*t))*np.exp(-t*30)
    return a*lp(s, 1800)*env(len(t), .004, 3.5)*np.minimum(1, (d - t)/.02)
def noise(d, lo, hi, a, dec=8):
    n = int(d*SR); x = bp(rng.standard_normal(n), lo, hi); return a*x/np.max(np.abs(x))*np.exp(-np.linspace(0, dec, n))
def kick(t0, a=.5):
    t = np.arange(int(.22*SR))/SR; put(a*np.sin(2*np.pi*np.cumsum(48 + 110*np.exp(-t*40))/SR)*np.exp(-t*13), t0)
def snare(t0, a=.22): put(noise(.16, 900, 7000, a, 9) + a*.5*np.sin(2*np.pi*190*np.arange(int(.16*SR))/SR)*np.exp(-np.arange(int(.16*SR))/SR*30), t0, -.05)
def hat(t0, a=.05, op=False): put(noise(.18 if op else .04, 7000, 15000, a, 6 if op else 18), t0, .35)
def bell(t0, m, a=.2, d=2.2):
    t = np.arange(int(d*SR))/SR; f = hz(m)
    s = sum(w*np.sin(2*np.pi*f*r*t)*np.exp(-t*k) for r, w, k in ((1, 1, 2.2), (2.76, .45, 4), (5.4, .25, 7), (8.9, .1, 10)))
    put(a*s*np.minimum(1, t/.002), t0)
def glide(t0, f0, f1, d, a, pan=0.0):
    t = np.arange(int(d*SR))/SR; f = f0*(f1/f0)**(t/d); put(a*np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*t/d), t0, pan)
def pop(t0, a=.14, f=900, pan=0.0):
    t = np.arange(int(.09*SR))/SR; put(a*np.sin(2*np.pi*np.cumsum(f*(1 + 1.4*np.exp(-t*60)))/SR)*np.exp(-t*40), t0, pan)
def rhodes(ms, t0, d, a):
    t = np.arange(int(d*SR))/SR
    s = sum(np.sin(2*np.pi*hz(m)*t + .6*np.sin(2*np.pi*hz(m)*2*t)*np.exp(-t*3)) for m in ms)/len(ms)
    put(a*s*(1 + .15*np.sin(2*np.pi*5*t))*np.minimum(1, t/.01)*np.exp(-t*.9), t0, 0)
def meow(t0, a=.06):
    t = np.arange(int(.38*SR))/SR; f = 520 + 380*np.sin(np.pi*t/.38)**1.5
    s = np.sin(2*np.pi*np.cumsum(f)/SR) + .4*np.sin(2*np.pi*np.cumsum(2*f)/SR)
    put(a*bp(s, 300, 3000)*np.sin(np.pi*t/.38), t0, .5)

B = 60/100; S16 = B/4
CH = [[64, 67, 71, 74], [61, 64, 67, 69]]                  # Em9 · A13 (voces del clav)
BASS = [(0, 40, 2), (3, 40, 1), (6, 52, 1), (8, 43, 2), (10, 45, 1), (12, 47, 1), (14, 50, 1),   # compás en Mi
        (16, 45, 2), (19, 45, 1), (22, 57, 1), (24, 43, 2), (26, 44, 1), (28, 45, 1), (30, 47, 1)]  # compás en La
CLAV = [2, 5, 7, 10, 13, 15]
def groove(t0, t1, full=True, a=1.0):
    n = 0
    while True:
        x = t0 + n*S16
        if x >= t1: break
        st = n % 32; bar = (n // 16) % 2
        if full:
            if st % 16 in (0, 10): kick(x, .5*a)
            if st % 16 in (4, 12): snare(x, .2*a)
            hat(x, (.05 if st % 2 == 0 else .03)*a, op=(st % 16 == 14))
        else:
            if st % 4 == 0: hat(x, .03*a)
        for (s, m, l) in BASS:
            if s == st: put(bass(m, l*S16*.95, .34*a), x)
        if st % 16 in CLAV:
            for k, m in enumerate(CH[bar]): put(clav(m, S16*1.6, .05*a), x + k*.004, -.25 + k*.15)
        n += 1

# intro: clics de vóxeles que llegan
for (pos, col, t0, o, sp) in R.CAL[::5]:
    put(noise(.03, 2500, 9000, .03 + .02*rng.random(), 20), t0 + .9 + rng.random()*.03, rng.uniform(-.6, .6))
for t0 in (1.5, 1.55): pop(t0, .08, 400)      # argollas
groove(.6, R.FLIPS[0], full=False, a=.8)
meow(2.5, .05)
# hojas que vuelan
for k, t0 in enumerate(R.FLIPS):
    put(noise(.32, 1500, 9000, .07, 6), t0, .6 if k % 2 == 0 else -.6)
glide(R.FLIPS[0], 300, 1400, R.T_LAND - R.FLIPS[0], .03)
for k in range(12): hat(R.FLIPS[0] + k*S16*2, .035)
put(noise(.25, 2000, 8000, .05, 10), 4.45, .5)      # manotazo del gato
# cae el 15 de octubre
bell(R.T_LAND, 88, .16); bell(R.T_LAND + .05, 83, .1)
kick(R.T_LAND, .55); put(noise(.5, 4000, 14000, .05, 5), R.T_LAND)
glide(6.75, 300, 700, .25, .05, .5)                  # el gato salta al calendario
groove(R.T_LAND + B, R.T_SLIDE)
for k in range(3): pop(9.9 + k*.3, .09, 700 + k*200, .4)    # burbujas de Punto pensando
put(noise(.7, 400, 4000, .06, 3), R.T_SLIDE)               # el calendario se va
for k in range(4): put(noise(.06, 150, 1200, .1, 14), 12.5 + k*.12, .4)   # llega el mostrador
groove(R.T_STEPS[0], R.T_OUT, a=1.0)
for t0 in R.T_STEPS:
    pop(t0, .16, 900); put(clav(76, .3, .07), t0 + .05, .3)
pop(13.3, .12, 1200, .5); pop(19.2, .12, 1300, .5)
meow(13.5, .045)
for k, m in enumerate([64, 67, 71, 76]): put(clav(m, .4, .06), 19.2 + k*.1, (k - 2)/4)
# cierre
kick(R.T_OUT, .45)
rhodes([52, 59, 62, 66, 69], R.T_OUT + .1, 5.0, .12)
for k, m in enumerate([71, 74, 78, 83]): bell(R.T_OUT + 2.8 + k*.18, m, .05, 1.6)
meow(R.T_OUT + 1.1, .04)
mix = np.stack([L, Rr], 1); fade = np.ones(NS); fl = int(1.2*SR); fade[-fl:] = np.linspace(1, 0, fl); mix *= fade[:, None]
mix /= np.max(np.abs(mix))*1.12
wavfile.write('audio_leydatos.wav', SR, (mix*32767).astype(np.int16)); print('ok')
