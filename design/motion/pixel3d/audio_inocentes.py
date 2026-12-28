"""Música original del reel de Inocentes (26 s): chiptune juguetón a 118 bpm con «pips» de mensajes →
el gato bota el cubo: falla y caída → silencio y «boing» de ¿Inocente? → arpegio que rearma → groove de vuelta → cierre suave."""
import sys, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
sys.argv = [sys.argv[0], '/tmp/_in_unused']
import inocentes_reel as I
SR = 48000; DUR = 26.0; N = int(SR*DUR); L = np.zeros(N); R = np.zeros(N); rng = np.random.default_rng(28)
def hz(m): return 440*2**((m-69)/12)
def put(s, t0, pan=0.0):
    i = int(t0*SR); n = min(len(s), N-i)
    if n > 0 and i >= 0: L[i:i+n] += s[:n]*(1-pan)/2*1.4; R[i:i+n] += s[:n]*(1+pan)/2*1.4
def env(n, a=.003, d=6.0): t = np.arange(n)/SR; return np.minimum(1, t/a)*np.exp(-t*d)
def sq(m, a, d=.18, duty=.5):
    t = np.arange(int(d*SR))/SR; ph = (hz(m)*t) % 1; s = np.where(ph < duty, 1., -1.)
    return a*sosfilt(butter(1, 5000, fs=SR, output='sos'), s)*env(len(t), .002, 10)
def tri(m, a, d=.25):
    t = np.arange(int(d*SR))/SR; ph = (hz(m)*t) % 1; return a*(4*np.abs(ph-.5)-1)*np.minimum(1, (d-t)/.01)
def noise(d, lo, hi, a, dec=8):
    n = int(d*SR); x = sosfilt(butter(2, [lo, hi], btype='band', fs=SR, output='sos'), rng.standard_normal(n)); return a*x/np.max(np.abs(x))*np.exp(-np.linspace(0, dec, n))
def kick(t0, a=.16):
    t = np.arange(int(.2*SR))/SR; put(a*np.sin(2*np.pi*np.cumsum(50 + 120*np.exp(-t*35))/SR)*np.exp(-t*14), t0)
def glide(t0, f0, f1, d, a, pan=0, wave='sin'):
    t = np.arange(int(d*SR))/SR; f = f0*(f1/f0)**(t/d); ph = np.cumsum(f)/SR
    s = np.sin(2*np.pi*ph) if wave == 'sin' else np.where(ph % 1 < .5, 1., -1.)
    put(a*s*np.sin(np.pi*t/d), t0, pan)
B = 60/118
mel = [76, 79, 81, 79, 76, 74, 72, 74, 76, 79, 84, 83, 81, 79, 76, 79]
bassl = [48, 48, 45, 45, 41, 41, 43, 43]
def groove(t0, t1, a=1.0):
    i = 0; x = t0
    while x < t1:
        if i % 2 == 0: kick(x, .13*a)
        put(noise(.04, 6000, 14000, .012*a, 16), x + B/2, .3)
        if i % 4 == 2: put(noise(.1, 1200, 6000, .04*a, 12), x, -.1)
        put(tri(bassl[(i//2) % 8] - 12, .09*a, B*.9), x)
        put(sq(mel[i % 16], .03*a, B*.45, .25), x, .2)
        if i % 2 == 1: put(sq(mel[(i+5) % 16] + 12, .014*a, B*.3, .125), x + B/2, -.3)
        x += B; i += 1
groove(.25, I.T_FALL - .1)
# pips de mensajes y respuestas
for lst in (I.BUB, I.BUB2):
    for (row, w, side, t0) in lst:
        put(sq(88 if side < 0 else 93, .04, .08, .5), t0, -.4 if side < 0 else .4)
        if side > 0: put(sq(98, .03, .06), t0 + .5, .4)
# el gato bota el cubo y todo se cae
glide(I.T_CAT + .25, 600, 1500, .2, .04, .5)
put(noise(.6, 200, 9000, .09, 3), I.T_FALL)
glide(I.T_FALL, 900, 60, .9, .07, 0, 'sq')
for k in range(24): put(noise(.03, 800, 6000, .05*rng.random(), 18), I.T_FALL + .2 + k*.04 + rng.random()*.03, rng.uniform(-.8, .8))
# ¿Inocente?: boing
glide(9.05, 160, 420, .35, .07); glide(9.4, 420, 220, .3, .05)
for x in np.arange(10.0, I.T_REB - 1.4, .5): put(sq(64, .015, .06), x)   # tictac de duda
# Punto piensa y rearma: arpegio ascendente
for k, m in enumerate([60, 64, 67, 72, 76, 79, 84, 88]): put(sq(m, .04, .12, .25), I.T_REB - 1.2 + k*.12, (k-4)/6)
put(noise(.5, 3000, 12000, .05, 5), I.T_REB)
groove(I.T_REB + .4, I.T_OUT - .1, 1.05)
# cierre suave
for k, m in enumerate([72, 76, 79, 84]): put(tri(m, .05, 1.6)*np.exp(-np.arange(int(1.6*SR))/SR*2), I.T_OUT + .3 + k*.35)
for k, m in enumerate([79, 84]): put(sq(m, .02, .5, .125), I.T_OUT + 2.4 + k*.2)
t = np.arange(int(4.5*SR))/SR
pad = (np.sin(2*np.pi*hz(60)*t) + np.sin(2*np.pi*hz(64)*t) + np.sin(2*np.pi*hz(67)*t))/3*.035*np.minimum(1, t/.8)
put(pad, I.T_OUT + .2)
mix = np.stack([L, R], 1); fade = np.ones(N); fade[-int(1.0*SR):] = np.linspace(1, 0, int(1.0*SR)); mix *= fade[:, None]
mix /= np.max(np.abs(mix))*1.12
wavfile.write('audio_inocentes.wav', SR, (mix*32767).astype(np.int16)); print('ok')
