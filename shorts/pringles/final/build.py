"""Pringles short: cut the ten clips to the voiceover, add push-ins, punches, shakes, flashes, captions and a CRISP stamp."""
import json, subprocess, math, os, re
FPS = 30
# (clip, src_start, seg_start, seg_end, speed, zoom0, zoom1, punches[(t_abs, amount)], shakes[(t_abs, amp_px)], pan_y0, pan_y1)
SEG = [
 ("s01", 0.40, 0.0, 4.6, 1.0, 1.00, 1.14, [(3.15, 0.10)], [(3.2, 22)], 0, 0),
 ("s02", 0.00, 4.6, 10.0, 1.0, 1.02, 1.16, [(9.2, 0.08)], [], 0, 0),
 ("s03", 0.00, 10.0, 14.2, 1.0, 1.00, 1.14, [(11.0, 0.07)], [], 0, 0),
 ("s04", 0.30, 14.2, 17.8, 1.0, 1.00, 1.18, [], [], 0, 0),
 ("s05", 0.20, 17.8, 20.4, 1.0, 1.02, 1.20, [(18.3, 0.08), (19.3, 0.08)], [], 0, 0),
 ("s06", 0.00, 20.4, 24.3, 1.0, 1.00, 1.12, [(21.0, 0.07), (23.3, 0.12)], [(23.35, 18)], 0, 0),
 ("s07", 0.00, 24.3, 30.2, 1.0, 1.04, 1.18, [(28.9, 0.08)], [(28.95, 14)], 0, 0),
 ("s08", 0.00, 30.2, 38.9, 0.69, 1.02, 1.30, [(33.0, 0.10), (36.0, 0.10)], [], 0, 0),
 ("s09", 0.00, 38.9, 43.0, 1.0, 1.04, 1.14, [(39.3, 0.12), (41.45, 0.14)], [(39.3, 26), (41.45, 30)], 0, 0),
 ("s10", 0.00, 43.0, 48.6, 1.0, 1.00, 1.16, [(43.5, 0.06), (44.3, 0.06)], [], 0, 0),
]
FLASH = [4.6, 10.0, 14.2, 17.8, 20.4, 24.3, 30.2, 38.9, 39.3, 41.45, 43.0]
os.makedirs("seg", exist_ok=True)
def expr_zoom(a, b, s0, s1, z0, z1, pun):
    d = b - a
    e = f"({z0}+({z1}-{z0})*t/{d})"
    for tp, amt in pun:
        tl = tp - a
        e += f"+{amt}*exp(-(t-{tl})*9)*gt(t,{tl})"
    return e
def expr_shake(a, sh, axis):
    e = "0"
    for ts, amp in sh:
        tl = ts - a; e += f"+{amp}*exp(-(t-{tl})*10)*gt(t,{tl})*sin((t-{tl})*{70 if axis == 'x' else 83})"
    return e
parts = []
for i, (clip, ss, a, b, sp, z0, z1, pun, sh, _, __) in enumerate(SEG if not os.path.exists('seg/all.mp4') else []):
    d = b - a; need = d * sp
    z = expr_zoom(a, b, ss, ss + need, z0, z1, pun)
    vf = (f"trim=start={ss}:duration={need + 0.05},setpts=(PTS-STARTPTS)/{sp},fps={FPS},scale=1080:1920:flags=lanczos,"
          f"scale=w='1080*({z})':h='1920*({z})':eval=frame:flags=bilinear,"
          f"crop=1080:1920:x='(iw-1080)/2+{expr_shake(a, sh, 'x')}':y='(ih-1920)/2+{expr_shake(a, sh, 'y')}',setsar=1,trim=duration={d},setpts=PTS-STARTPTS")
    out = f"seg/{i:02d}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{clip}.mp4", "-vf", vf, "-an", "-c:v", "libx264", "-crf", "14", "-preset", "fast", "-pix_fmt", "yuv420p", out], check=True)
    parts.append(out)
if parts:
    open("seg/list.txt", "w").write("".join(f"file '{os.path.abspath(p)}'\n" for p in parts))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "seg/list.txt", "-c", "copy", "seg/all.mp4"], check=True)
# ---- captions (ASS) ----
W = json.load(open("words.json"))
FIX = {"Pringlescan": ["Pringles", "can"], "Frederick": ["Fredric"], "Bower": ["Baur"], "2008,": ["2008,"]}
words = []
for s, e, t in W:
    if t in FIX:
        parts_ = FIX[t]
        if len(parts_) == 2: m = s + (e - s) * 0.55; words += [(s, m, parts_[0]), (m, e, parts_[1])]
        else: words.append((s, e, parts_[0]))
    else: words.append((s, e, t))
# extend the last word of each phrase a little so the caption doesn't vanish early
chunks, cur = [], []
for w in words:
    if cur and sum(len(x[2]) for x in cur) + len(cur) + len(w[2]) > 17: chunks.append(cur); cur = []
    cur.append(w)
    if len(cur) >= 3 or sum(len(x[2]) for x in cur) + len(cur) > 17 or re.search(r"[.,?!]$", w[2]): chunks.append(cur); cur = []
if cur: chunks.append(cur)
def ts(t): h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60; return f"{h}:{m:02d}:{s:05.2f}"
ass = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "WrapStyle: 2", "",
       "[V4+ Styles]", "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding",
       "Style: Cap,Inter,96,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,9,4,2,40,40,520,1",
       "Style: Big,Inter,260,&H0000E5FF,&H0000E5FF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,14,6,5,40,40,0,1",
       "Style: Stamp,Inter,240,&H002828E8,&H002828E8,&H00FFFFFF,&H00000000,-1,0,0,0,100,100,4,0,1,16,0,5,40,40,0,1",
       "Style: Lower,Inter,64,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,4,0,1,6,2,2,40,40,420,1", "",
       "[Events]", "Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text"]
for ci, ch in enumerate(chunks):
    for wi, (s, e, t) in enumerate(ch):
        end = ch[wi + 1][0] if wi + 1 < len(ch) else min(e + 0.35, chunks[ci + 1][0][0] if ci + 1 < len(chunks) else e + 0.35)
        txt = ""
        for wj, (_, _, tw) in enumerate(ch):
            tw = re.sub(r"[.,]$", "", tw).upper()
            txt += (r"{\c&H0000E5FF&}" if wj == wi else r"{\c&H00FFFFFF&}") + tw + " "
        pop = r"{\fscx118\fscy118\t(0,90,\fscx100\fscy100)}" if wi == 0 or True else ""
        ass.append(f"Dialogue: 1,{ts(s)},{ts(end)},Cap,,0,0,0,,{pop}{txt.strip()}")
def ev(style, a, b, text, extra=""): ass.append(f"Dialogue: 2,{ts(a)},{ts(b)},{style},,0,0,0,,{extra}{text}")
ev("Big", 10.95, 12.4, "2008", r"{\an8\pos(540,420)\fscx260\fscy260\t(0,120,\fscx100\fscy100)\fad(0,200)}")
ev("Lower", 31.9, 34.2, "HIGH COURT · LONDON", r"{\an2\pos(540,1480)\fad(150,250)}")
ev("Big", 40.45, 42.0, "2009", r"{\an8\pos(540,420)\fscx260\fscy260\t(0,120,\fscx100\fscy100)\fad(0,200)}")
ev("Stamp", 41.45, 43.1, "CRISP", r"{\an5\pos(540,800)\frz-9\fscx420\fscy420\t(0,110,\fscx100\fscy100)\fad(0,180)}")
open("caps.ass", "w").write("\n".join(ass) + "\n")
# ---- grade + flashes + vignette + captions ----
fl = "+".join(f"0.35*max(0,1-abs(t-{t})/0.07)" for t in FLASH)
vf = (f"eq=contrast=1.06:saturation=1.12:brightness='{fl}':eval=frame,vignette=PI/5.5,unsharp=5:5:0.5:5:5:0.0,"
      f"ass=caps.ass:fontsdir=/usr/share/fonts/opentype/inter")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "seg/all.mp4", "-vf", vf, "-an", "-c:v", "libx264", "-crf", "19", "-preset", "medium", "-pix_fmt", "yuv420p", "video.mp4"], check=True)
# ---- audio loudness and mux ----
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "mix.wav", "-af", "loudnorm=I=-14.6:TP=-2.5:LRA=9,aresample=48000", "-c:a", "aac", "-b:a", "192k", "audio.m4a"], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "video.mp4", "-i", "audio.m4a", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "copy", "-movflags", "+faststart", "-shortest", "pringles-final.mp4"], check=True)
print("done")
