"""Dragon trailer: drone, heartbeat, thunder, whooshes, a riser into the fire, big booms, a choir-ish pad. 24 s, 48 kHz stereo."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "iacocca", "audio"))
from voices import *
from scipy.io import wavfile
D = 24.0
tr = np.zeros(int(D * SR)); mu = np.zeros(int(D * SR)); fx = np.zeros(int(D * SR))
def whoosh(d=0.6, up=True):
    x = tt(d); n = blp(noise(d), 3500 if up else 2000, 2); k = (x / d) if up else (1 - x / d)
    return n * np.sin(np.pi * np.clip(x / d, 0, 1)) ** 1.4 * (0.2 + 0.8 * k) * 0.6
def thunder(d=3.0):
    x = tt(d); n = blp(noise(d), 260, 2); return n * np.exp(-x * 1.2) * (1 + 0.6 * np.sin(x * 9)) * 0.9
def crackle(d):
    n = hp1(noise(d), 1500); g = (rng.random(len(n)) > 0.9985).astype(float); g = np.convolve(g, np.exp(-np.arange(400) / 60.0), "same")
    return n * g * 0.5
# --- music: the low drone from 0, a minor pad swelling to the title, a big riser into the fire ---
put(mu, drone(D), 0, 0.5)
for t, ch in [(2.0, [45, 52, 57]), (6.0, [43, 50, 55]), (9.5, [41, 48, 53]), (13.0, [40, 47, 52]), (19.0, [45, 52, 57, 64])]:
    put(mu, pad(ch, 5.5 if t < 19 else 5.0, att=1.2, rel=1.5, bright=0.3), t, 0.55)
put(mu, swell([45, 52, 57], 3.0, up=12, bright=0.8), 9.7, 0.7)       # the riser into the fire
put(mu, choir([57, 60, 64], 5.0, att=2.0), 19.0, 0.5)
for b in np.arange(2.0, 12.4, 0.85): put(fx, heartbeat(), b, 0.45)    # the heart under the establishing shots
# --- fx ---
put(fx, subdrop(3.0), 2.0, 0.7)
for t in (2.0, 6.0, 9.5): put(fx, whoosh(0.7), t - 0.5, 0.7)
put(fx, whoosh(0.5, False), 12.1, 0.5)
put(fx, thunder(3.5), 3.0, 0.8); put(fx, thunder(2.5), 6.4, 0.5)
put(fx, roar(2.5, 1.0), 6.8, 0.6)                                    # the dragon wakes
put(fx, boom(1.0), 13.0, 1.0); put(fx, roar(4.5, 1.4), 13.0, 0.9)    # fire
put(fx, crackle(5.0), 13.0, 0.9)
put(fx, boom(0.9), 16.0, 0.7)
put(fx, boom(1.2), 19.15, 1.0); put(fx, subdrop(3.5, 70, 25), 19.15, 0.9)   # title
put(fx, ding(84), 21.0, 0.3)
# silence before the fire: duck everything 12.4-13.0
gain = np.ones(len(tr)); a, b = int(12.35 * SR), int(13.0 * SR); gain[a:b] = 0.0
mix = (mu * gain + fx * gain)
mix *= np.clip(np.minimum(np.arange(len(mix)) / (SR * 0.3), (len(mix) - np.arange(len(mix))) / (SR * 1.2)), 0, 1)
mix = np.tanh(mix * 1.1) / 1.1
st = np.stack([mix, mix], 1)
wavfile.write("mix.wav", SR, (np.clip(st, -1, 1) * 32767 * 0.95).astype(np.int16)); print("ok", len(mix) / SR)
