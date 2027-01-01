"""Música original del reel de Año Nuevo de Punto (30 s): marimba suave con reloj (último día) → entran
Zarpio y Kilo con bajo y efectos → cuenta regresiva con tictac → explosión y fiesta a 124 bpm con
fuegos artificiales → campanas finales."""
import sys, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
sys.argv = [sys.argv[0], '/tmp/_an_unused']
import anonuevo_reel as A
SR = 48000; DUR = 30.0; N = int(SR*DUR); L = np.zeros(N); R = np.zeros(N); rng = np.random.default_rng(31)
def hz(m): return 440*2**((m-69)/12)
def put(s, t0, pan=0.0):
    i = int(t0*SR); n = min(len(s), N-i)
    if n > 0 and i >= 0: L[i:i+n] += s[:n]*(1-pan)/2*1.4; R[i:i+n] += s[:n]*(1+pan)/2*1.4
def env(n, a=.003, d=4.0): t = np.arange(n)/SR; return np.minimum(1, t/a)*np.exp(-t*d)
def marimba(m, a, d=.6):
    t = np.arange(int(d*SR))/SR; f = hz(m); return a*(np.sin(2*np.pi*f*t) + .25*np.sin(2*np.pi*f*4*t)*np.exp(-t*30))*env(len(t), .002, 7)
def bell(m, a, d=1.6):
    t = np.arange(int(d*SR))/SR; f = hz(m); return a*(np.sin(2*np.pi*f*t) + .4*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*6))*env(len(t), d=3/d)
def noise(d, lo, hi, a, dec=8):
    n = int(d*SR); x = sosfilt(butter(2, [lo, hi], btype='band', fs=SR, output='sos'), rng.standard_normal(n)); return a*x/np.max(np.abs(x))*np.exp(-np.linspace(0, dec, n))
def kick(t0, a=.2, d=.3):
    t = np.arange(int(d*SR))/SR; put(a*np.sin(2*np.pi*np.cumsum(48 + 110*np.exp(-t*28))/SR)*np.exp(-t*10), t0)
def clap(t0, a=.05):
    for k in range(3): put(noise(.12, 900, 6000, a*(.6 if k < 2 else 1), 10), t0 + k*.012, .1)
def hat(t0, a=.012): put(noise(.05, 6000, 15000, a, 14), t0, .3)
def rim(t0, a=.03): put(noise(.04, 1500, 4000, a, 20), t0, -.2)
def pad(ms, t0, t1, a):
    t = np.arange(int((t1-t0)*SR))/SR; s = sum(np.sin(2*np.pi*hz(m)*t) + .2*np.sin(2*np.pi*hz(m)*2.003*t) for m in ms)/len(ms)
    put(a*s*np.minimum(1, t/.5)*np.minimum(1, (t1-t0-t)/.5), t0)
def bass(m, t0, d, a=.11):
    t = np.arange(int(d*SR))/SR; put(a*np.tanh(1.6*np.sin(2*np.pi*hz(m)*t))*np.exp(-t*2.5)*np.minimum(1, (d-t)/.02), t0)
def glide(t0, f0, f1, d, a, pan=0):
    t = np.arange(int(d*SR))/SR; f = f0*(f1/f0)**(t/d); put(a*np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*t/d), t0, pan)
def stab(ms, t0, a=.05, d=.22):
    t = np.arange(int(d*SR))/SR
    s = sum(np.sign(np.sin(2*np.pi*hz(m)*t))*.5 + np.sin(2*np.pi*hz(m)*t) for m in ms)/len(ms)
    s = sosfilt(butter(2, 3500, fs=SR, output='sos'), s); put(a*s*env(len(t), .004, 9), t0)

# 1) último día: marimba y reloj (0–10.8), 100 bpm en Fa
B = .6
mel = [72, 77, 81, 79, 77, 74, 76, 77, 81, 84, 82, 81, 79, 77, 76, 74]
chords = [[53, 57, 60], [50, 53, 57], [46, 50, 53], [48, 52, 55]]
for i in range(int(10.8/B)):
    x = .2 + i*B
    if i % 2 == 0: kick(x, .09)
    else: rim(x)
    hat(x + B/2)
    if i % 4 == 0: pad(chords[(i//4) % 4], x, x + 4*B, .03)
    if i >= 1: put(marimba(mel[i % 16], .05), x, .2*np.sin(i))
    if i % 2 == 1: put(marimba(mel[(i+3) % 16] - 12, .03), x + B/2, -.25)
for t0 in (A.T_ROSA, A.T_FER, A.T_CARLA): glide(t0 + .05, 300, 900, .18, .05, .2); put(marimba(84, .05), t0 + .2)
glide(A.T_CAT, 400, 1400, .25, .04, .5); glide(A.T_CAT + .28, 1400, 700, .2, .03, .5)
# 2) llegan Zarpio y Kilo (10.8–18.6): se suma el bajo
for i in range(int(7.8/B)):
    x = 10.8 + i*B
    if x > 18.5: break
    kick(x, .13 if i % 2 == 0 else .08); hat(x + B/2); hat(x + B*.75, .006)
    if i % 2 == 1: clap(x, .03)
    c = chords[(i//2) % 4]; bass(c[0] - 12, x, B*.9)
    if i % 2 == 0: put(marimba(c[2] + 24, .04), x + B/4, .3)
glide(A.T_ZAR, 1200, 150, .55, .05); kick(A.T_ZAR + .55, .25, .4); put(noise(.2, 200, 1500, .05, 6), A.T_ZAR + .55)
for k in range(3): glide(A.T_KILO + k*.27, 180, 520, .2, .05, -.4)
for t0, m in ((A.T_LED_Z, 88), (A.T_LED_K, 91)):
    put(bell(m, .05, .4), t0); put(bell(m + 7, .05, .4), t0 + .1)
# 3) cuenta regresiva (18.6–21.2)
for x in np.arange(18.6, 21.2, .4): put(noise(.03, 2500, 6000, .03, 25), x, (-.3 if int(x*5) % 2 else .3))
for n, t0 in enumerate(A.T_COUNT): put(bell([81, 84, 88][n], .08, .7), t0)
riser = noise(2.4, 500, 9000, .05, 0) * np.linspace(0, 1, int(2.4*SR))**2; put(riser, A.T_BOOM - 2.4)
# 4) explosión y fiesta (21.2–25.6), 124 bpm
kick(A.T_BOOM, .32, .6); put(noise(1.2, 60, 3000, .14, 4), A.T_BOOM)
B2 = 60/124; prog2 = [[65, 69, 72, 76], [62, 65, 69, 72], [58, 62, 65, 69], [60, 64, 67, 70]]
for i in range(int((A.T_OUT - A.T_BOOM - .3)/B2) + 1):
    x = A.T_BOOM + .3 + i*B2
    kick(x, .17); hat(x + B2/2, .016)
    if i % 2 == 1: clap(x, .05)
    c = prog2[(i//4) % 4]; bass(c[0] - 24, x, B2*.5, .12); bass(c[0] - 12, x + B2/2, B2*.4, .08)
    stab(c, x + B2/2, .045)
    if i % 2 == 0: put(bell(c[3] + 12, .03, .8), x, .3*np.sin(i))
# fuegos artificiales: silbido + estallido + chisporroteo
for (t0, x, y, col, n, big) in A.FW:
    pan = (x - 540)/700
    glide(t0, 900, 2400, .5, .012*big, pan)
    put(noise(.5, 80, 2500, .07*big, 7), t0 + .55, pan)
    for k in range(10): put(noise(.02, 3000, 12000, .02*big, 20), t0 + .7 + k*.07 + rng.random()*.05, pan + rng.uniform(-.2, .2))
# 5) cierre: campanas y pad (25.6–30)
pad([65, 69, 72, 77], A.T_OUT, 30, .045)
for j, m in enumerate([77, 81, 84, 89, 93]): put(bell(m, .06, 2.2), A.T_OUT + .2 + j*.12, (j-2)/3)
for j, m in enumerate([84, 81, 77, 72]): put(bell(m, .045, 2.0), 27.4 + j*.3, (j-1.5)/3)
mix = np.stack([L, R], 1); fade = np.ones(N); fade[-int(1.2*SR):] = np.linspace(1, 0, int(1.2*SR)); mix *= fade[:, None]
mix /= np.max(np.abs(mix))*1.12
wavfile.write('audio_anonuevo.wav', SR, (mix*32767).astype(np.int16)); print('ok')
