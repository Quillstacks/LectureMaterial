"""Stall rung: a scrolling waveform of a real poultry recording.
Audio: "WWS Poultryenclosure" (Work With Sounds / Museum of Municipal Engineering, CC BY 4.0,
Wikimedia Commons): ducks, geese and hens in a museum enclosure in Szreniawa, Poland. Healthy
background sound, not a diagnosis; no model ran on it. Bars are the recording's real loudness.
usage: poultry_wave_clip.py <audio> <out.mp4>"""
import subprocess, sys
import numpy as np, cv2
audio, out = sys.argv[1:3]
W, H, VIS, FPS, T = 1024, 960, 842, 30, 12.0
BG, GOLD = (27, 23, 22), (66, 197, 245)              # BGR
BAR, STEP, SECONDS_VISIBLE = 6, 10, 5.0
SR = 16000
pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", audio, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                     capture_output=True, check=True).stdout
x = np.frombuffer(pcm, np.float32)
# the loudest stretch, so the loop is not mostly quiet
win = int(T * SR); e = np.convolve(x * x, np.ones(SR) / SR, "same")
start = int(np.argmax(np.convolve(e, np.ones(win) / win, "valid")))
x = x[start:start + win]
bars_visible = W // STEP
hop = int(SECONDS_VISIBLE * SR / bars_visible)
rms = np.array([np.sqrt(np.mean(x[i:i + hop] ** 2)) for i in range(0, len(x) - hop, hop)])
rms = (rms / np.percentile(rms, 99)).clip(0, 1) ** 0.75
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS),
                       "-i", "-", "-c:v", "libx264", "-crf", "20", "-preset", "slow", "-pix_fmt", "yuv420p", "-an",
                       "-movflags", "+faststart", out], stdin=subprocess.PIPE)
cy, amp = VIS // 2, 300
n = len(rms)
for f in range(int(T * FPS)):
    pos = f / (T * FPS) * n                           # wraps, so the loop closes
    im = np.full((H, W, 3), BG, np.uint8)
    frac = pos - int(pos)
    for k in range(bars_visible + 2):
        v = rms[(int(pos) + k) % n]
        x0 = int((k - frac) * STEP)
        h = max(2, int(v * amp))
        cv2.rectangle(im, (x0, cy - h), (x0 + BAR - 1, cy + h), GOLD, -1, cv2.LINE_AA)
    ff.stdin.write(im.tobytes())
ff.stdin.close(); ff.wait(); print("bars", n, "start s", round(start / SR, 1))
