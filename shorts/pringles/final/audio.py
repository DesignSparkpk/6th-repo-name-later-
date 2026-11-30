"""Pringles short: music bed + SFX built with the shared numpy synth kit, mixed under the owner's voiceover.
usage: python3 audio.py  -> mix.wav (48 kHz stereo, loudness set afterwards by ffmpeg)"""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "iacocca", "audio"))
from voices import *
from scipy.io import wavfile
from scipy.signal import sosfilt, butter
D = 48.6
VO = "/root/.claude/uploads/2dabb5f4-f0fd-59d1-8858-308857141566/2eb6f8f3-untitled-project.wav"
sr, v = wavfile.read(VO); v = v.astype(np.float32) / 32768
if v.ndim > 1: v = v.mean(1)
assert sr == SR, (sr, SR)
# voice: high-pass, a touch of presence, gentle level
v = sosfilt(butter(2, 70, "high", fs=SR, output="sos"), v)
vo = np.zeros(int(D * SR)); vo[: len(v)] = v[: len(vo)]
vo = vo / (np.abs(vo).max() + 1e-9) * 0.9
# ---- cuts (seconds) ----
CUTS = [4.6, 10.0, 14.2, 17.8, 20.4, 24.3, 30.2, 38.9, 43.0]
# ---- music: slow, sad piano-ish pad + glock arps; darker pulse in the twist; resolve at the end ----
mus = np.zeros(int(D * SR))
SAD = [(45, [57, 60, 64]), (41, [57, 60, 65]), (48, [55, 60, 64]), (43, [55, 59, 62])]   # Am F C G
for i in range(12):
    t = i * 4.0
    if t >= D: break
    root, ch = SAD[i % 4]
    if 30.2 <= t < 38.9: ch = [m - 12 + (1 if k == 1 else 0) for k, m in enumerate(ch)]
    put(mus, pad(ch, 4.4, att=1.2, rel=1.4, bright=0.25), t, 0.55)
    put(mus, sbass(root, 3.6), t, 0.5)
    for k, m in enumerate(ch + [ch[1]]):
        if t < 30.2 or t >= 38.9: put(mus, glock(m + 12, 1.6), t + 0.5 * k + 0.25, 0.32)
# the twist: a heartbeat pulse and a riser into the verdict
for b in np.arange(30.4, 38.8, 0.8): put(mus, heartbeat(), b, 0.5)
put(mus, swell([57, 60, 64], 8.5, up=12, bright=0.6), 30.3, 0.5)
# the end: a warm major chord and a rising glock line
for k, m in enumerate([64, 67, 72, 76, 79]): put(mus, glock(m, 2.2), 43.8 + 0.42 * k, 0.4)
put(mus, pad([60, 64, 67, 72], 6.0, att=1.5, rel=2.5, bright=0.35), 43.0, 0.6)
mus = mus * np.clip(np.minimum(np.arange(len(mus)) / (SR * 0.5), (len(mus) - np.arange(len(mus))) / (SR * 2.4)), 0, 1)
# duck the music under the voice
env_v = np.abs(vo); win = int(0.12 * SR); env_v = np.convolve(env_v, np.ones(win) / win, "same"); env_v = np.clip(env_v * 5, 0, 1)
mus = mus * (1 - 0.62 * env_v) * 0.55
# ---- sfx ----
sfx = np.zeros(int(D * SR))
def whoosh(d=0.45, up=True):
    x = tt(d); n = blp(noise(d), 3000 if up else 1800, 2); k = (x / d) if up else (1 - x / d)
    return n * np.sin(np.pi * np.clip(x / d, 0, 1)) ** 1.5 * (0.2 + 0.8 * k) * 0.5
for c in CUTS: put(sfx, whoosh(0.4), c - 0.32, 0.55)
put(sfx, subdrop(2.6), 0.0, 0.6); put(sfx, thud(1.0, 52), 3.15, 0.8); put(sfx, boom(0.5), 3.15, 0.5)          # hook: the tube
put(sfx, ding(88), 9.3, 0.5)                                                                                    # the lab: success
rain = blp(noise(8.0), 5000, 2) * 0.05; rain *= fade(8.0, 0.8, 0.8); put(sfx, rain, 10.0, 1.0)                   # the rain
put(sfx, carpass(1.8), 14.45, 0.5)
put(sfx, boing(0.5), 18.0, 0.5); put(sfx, boing(0.45), 18.9, 0.4)                                               # the argument
put(sfx, clunk(), 23.35, 0.8)                                                                                   # "the original"
put(sfx, thud(0.9, 48), 28.95, 0.9); put(sfx, ping(3136), 29.4, 0.4)                                            # the burial
put(sfx, scratch(), 30.25, 0.7)                                                                                 # "But here's the twist"
for k in range(5): put(sfx, ping(3000 + 200 * k), 33.0 + 0.7 * k, 0.1)
put(sfx, clunk(), 39.3, 1.0); put(sfx, boom(0.9), 39.3, 0.8)                                                    # gavel: they won
for k in range(14): put(sfx, ping(2400 + 150 * (k % 6)), 39.5 + 0.09 * k, 0.12)                                 # confetti
put(sfx, clunk(), 41.45, 1.0); put(sfx, thud(1.0, 55), 41.45, 0.9)                                              # gavel 2 + the CRISP stamp
put(sfx, sad_trombone(), 41.9, 0.0)
put(sfx, ding(96), 44.3, 0.5)
mix = vo * 1.0 + mus + sfx * 0.9
mix = np.tanh(mix * 0.9) / 0.9
mix = np.stack([mix, mix], 1)
wavfile.write("mix.wav", SR, (np.clip(mix, -1, 1) * 32767).astype(np.int16)); print("ok", len(mix) / SR, "s")
