"""Música original del reel de Navidad de Punto (30 s): caja de música con cascabeles (noche con nieve) →
tambores metálicos tropicales (31 °C) → lluvia con pad suave → pop navideño con cascabeles (arcoíris) → campanas finales."""
import numpy as np, random
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
SR = 48000; DUR = 30.0; N = int(SR*DUR); L = np.zeros(N); R = np.zeros(N); rng = np.random.default_rng(7)
def hz(m): return 440*2**((m-69)/12)
def put(s, t0, pan=0.0):
    i = int(t0*SR); n = min(len(s), N-i)
    if n > 0: L[i:i+n] += s[:n]*(1-pan)/2*1.4; R[i:i+n] += s[:n]*(1+pan)/2*1.4
def env(n, a=.003, d=4.0): t = np.arange(n)/SR; return np.minimum(1, t/a)*np.exp(-t*d)
def bell(m, a, d=1.0, pan=0):
    t = np.arange(int(d*SR))/SR; f = hz(m)
    put(a*(np.sin(2*np.pi*f*t) + .4*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*6))*env(len(t), d=4/d), 0 if False else 0, 0) if False else None
    s = a*(np.sin(2*np.pi*f*t) + .4*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*6))*env(len(t), d=4/d); return s
def pluck(m, a, d=.4, damp=2.0):
    t = np.arange(int(d*SR))/SR; f = hz(m); s = sum(np.sin(2*np.pi*f*k*t)/k**damp for k in range(1, 6)); return a*s*env(len(t), d=1/d*3)
def steel(m, a, d=.5):
    t = np.arange(int(d*SR))/SR; f = hz(m); s = np.sin(2*np.pi*f*t) + .5*np.sin(2*np.pi*f*2.0*t) + .3*np.sin(2*np.pi*f*3.02*t); return a*s*env(len(t), .002, 5)
def noise(d, lo, hi, a, dec=8):
    n = int(d*SR); x = sosfilt(butter(2, [lo, hi], btype='band', fs=SR, output='sos'), rng.standard_normal(n)); return a*x/np.max(np.abs(x))*np.exp(-np.linspace(0, dec, n))
def kick(t0, a=.2):
    t = np.arange(int(.25*SR))/SR; put(a*np.sin(2*np.pi*np.cumsum(50 + 90*np.exp(-t*30))/SR)*np.exp(-t*12), t0)
def snare(t0, a=.06): put(noise(.16, 1200, 7000, a, 9), t0, .1)
def jingle(t0, a=.03): put(noise(.12, 5000, 14000, a, 10), t0, .35)
def pad(ms, t0, t1, a):
    t = np.arange(int((t1-t0)*SR))/SR; s = sum(np.sin(2*np.pi*hz(m)*t) + .25*np.sin(2*np.pi*hz(m)*2*t) for m in ms)/len(ms)
    put(a*s*np.minimum(1, t/.6)*np.minimum(1, (t1-t0-t)/.6), t0)
def bass(m, t0, d, a=.12):
    t = np.arange(int(d*SR))/SR; put(a*np.tanh(1.5*np.sin(2*np.pi*hz(m)*t))*np.exp(-t*2)*np.minimum(1, (d-t)/.02), t0)
def glide(t0, f0, f1, d, a):
    t = np.arange(int(d*SR))/SR; f = f0*(f1/f0)**(t/d); put(a*np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*t/d), t0)
R0 = random.Random(1)
# 1) noche: caja de música en 3/4 y cascabeles (0–6.3)
mb = [79, 83, 86, 84, 83, 79, 81, 83, 79, 76, 78, 79, 81, 79, 76, 74]
for i in range(16):
    x = .2 + i*.38
    if x > 6.2: break
    put(bell(mb[i], .045, 1.4), x, .15*np.sin(i)); 
    if i % 3 == 0: put(bell(mb[i]-24, .035, 1.8), x, -.2)
for x in np.arange(.2, 6.2, .19): jingle(x, .012)
pad([55, 59, 62, 66], 0, 6.4, .035)
for i in range(60): put(bell(R0.choice([84, 86, 88, 91, 93, 95]), .014, .3), .9 + R0.random()*2.8, R0.uniform(-.7, .7))
for j, m in enumerate([79, 83, 86, 91, 95]): put(bell(m, .06, 1.4), 5.0 + j*.05, (j-2)/3)
# 2) 31 °C: tambores metálicos tropicales (6.3–11.2)
glide(6.4, 200, 1400, 2.2, .04)
B = 60/104; prog_ = [[60, 64, 67], [65, 69, 72], [67, 71, 74], [60, 64, 67]]
t = 6.6; bar = 0
while t < 11.0:
    c = prog_[bar % 4]
    for k in range(8):
        x = t + k*B/2
        if x > 11.0: break
        if k in (0, 3, 5, 6): put(steel(c[k % 3]+12, .05), x, .25)
        put(noise(.05, 3000, 9000, .012, 12), x, -.3)                    # güiro
        if k in (0, 4): kick(x, .14)
    bass(c[0]-24, t, B*1.4); bass(c[0]-17, t + 2*B, B*1.2)
    t += 4*B; bar += 1
# 3) lluvia (11.2–15.8)
rain = sosfilt(butter(2, [1200, 9000], btype='band', fs=SR, output='sos'), rng.standard_normal(int(4.8*SR)))
put(.03*rain/np.max(np.abs(rain))*np.minimum(1, np.arange(len(rain))/SR/.6)*np.minimum(1, (4.8 - np.arange(len(rain))/SR)/.6), 11.1)
put(noise(1.6, 40, 200, .09, 2), 11.6, 0)                                 # trueno lejano
pad([57, 60, 64, 67], 11.4, 15.9, .04); pad([53, 57, 60, 64], 13.4, 15.9, .03)
for i, m in enumerate([72, 71, 67, 64, 69, 67, 64, 62]): put(pluck(m, .04, .8, 1.6), 11.9 + i*.5, .2)
glide(11.8, 300, 900, .18, .06)                                          # se abre el paraguas
# 4) arcoíris: pop navideño con cascabeles (15.8–25.2)
B = 60/128; prog_ = [[55, 59, 62], [52, 55, 59], [48, 52, 55], [50, 54, 57]]
mel = [79, 81, 83, 86, 83, 81, 79, 76, 78, 79, 81, 83, 81, 79, 78, 74]
t = 16.0; bar = 0
while t < 25.0:
    c = prog_[bar % 4]
    for b in range(4):
        x = t + b*B
        if x > 25.0: break
        kick(x, .15 if b % 2 == 0 else .07)
        if b % 2: snare(x, .05)
        jingle(x + B/2, .02); jingle(x, .012)
        for m in c: put(pluck(m+12, .02, .3, 1.8), x + B/2, -.2)
        put(bell(mel[(bar*4 + b) % 16], .03, .6), x, .2)
    bass(c[0]-12, t, B*1.8); bass(c[0]-12, t + 2*B, B*1.8)
    t += 4*B; bar += 1
for j, m in enumerate([72, 76, 79, 84]): put(bell(m, .04, .8), 16.6 + j*.12, .3)
glide(18.6, 500, 1100, .12, .06); glide(18.9, 700, 1000, .35, .05); glide(19.2, 1000, 600, .35, .04)   # tapa y «miau»
# 5) cierre: campanas (25.2–30)
pad([55, 62, 67, 71], 25.2, 29.8, .05)
for j, m in enumerate([67, 71, 74, 79, 83, 86]): put(bell(m, .05, 2.0), 25.5 + j*.06, (j-3)/4)
for x in np.arange(25.4, 28.5, .19): jingle(x, .01)
for i, m in enumerate([83, 81, 79, 74, 79]): put(bell(m, .04, 1.4), 26.6 + i*.42, .1)
out = np.stack([L, R], 1); fade = np.ones(N); fo = int(29.0*SR); fade[fo:] = np.linspace(1, 0, N-fo); out *= fade[:, None]; out *= .88/np.abs(out).max()
wavfile.write('audio_navidad.wav', SR, (out*32767).astype(np.int16)); print('ok')
