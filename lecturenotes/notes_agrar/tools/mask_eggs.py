"""Egg rung: SAM 2.1 tiny masks on ZC-DINO-ER mixhen3.mp4, tracked per egg.
A track prompts SAM from its own last mask, shifted by its pan velocity, so a
white-balance flicker that kills the colour seed does not lose the egg. The seed
only opens new tracks, at the left edge, where eggs enter. Ids are entry order and
the labels are the paper's notebook result: egg 1 intact, eggs 2 and 3 cracked.
usage: mask_eggs.py <src.mp4> <weights> <outdir> <start_s> <end_s> [every_n]"""
import sys, json, cv2, numpy as np
from scipy import ndimage as ndi
from ultralytics import SAM
src, weights, out, t0, t1 = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]), float(sys.argv[5])
every = int(sys.argv[6]) if len(sys.argv) > 6 else 2
GREEN, RED = (70, 210, 70), (40, 40, 235)                # BGR
LABEL = {1: GREEN, 2: RED, 3: RED}
ALPHA, H, W = 0.34, 540, 960

model = SAM(weights)
cap = cv2.VideoCapture(src)
fps = cap.get(cv2.CAP_PROP_FPS)
start, end = int(t0 * fps), int(t1 * fps)
cap.set(cv2.CAP_PROP_POS_FRAMES, start)

def seed_circles(f):
    b, g, r = [c.astype(np.int16) for c in cv2.split(f)]
    m = ndi.binary_opening((r > b + 12) & (r > 40), iterations=6)
    lab, n = ndi.label(ndi.binary_dilation(m, iterations=22))
    res = []
    for i in range(1, n + 1):
        pts = np.argwhere(m & (lab == i))
        if len(pts) < 6000: continue
        (cx, cy), rad = cv2.minEnclosingCircle(pts[:, ::-1].astype(np.float32))
        res.append((cx, cy, rad))
    return sorted(res)

def segment(f, cx, cy, rad):
    pts = [(cx, cy)] + [(cx + .6 * rad * np.cos(a), cy + .6 * rad * np.sin(a))
                        for a in (np.pi/4, 3*np.pi/4, 5*np.pi/4, 7*np.pi/4)]
    pts = [[int(x), int(y)] for x, y in pts if 2 <= x < W-2 and 2 <= y < H-2]
    if not pts: return None
    r = model(f, points=[pts], labels=[[1]*len(pts)], device="mps", verbose=False)[0]
    if r.masks is None or not len(r.masks.data): return None
    m = r.masks.data[0].cpu().numpy().astype(bool)
    lab, n = ndi.label(m)
    if n > 1: m = lab == (1 + np.argmax(ndi.sum(m, lab, range(1, n + 1))))
    m = ndi.binary_fill_holes(m)
    return cv2.GaussianBlur(m.astype(np.float32), (0, 0), 3) > .5

def solidity(m):
    cs, _ = cv2.findContours(m.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    c = max(cs, key=cv2.contourArea)
    return cv2.contourArea(c) / max(cv2.contourArea(cv2.convexHull(c)), 1)

def shift(m, dx):
    return np.roll(m, int(round(dx)), axis=1) & ~(np.arange(W) < int(round(dx)))[None, :] if dx >= 0 else np.roll(m, int(round(dx)), axis=1)

tracks, next_id, log, idx = {}, 1, [], start      # id -> dict(mask, cx, cy, r, vx)
while idx < end:
    ok, f = cap.read()
    if not ok: break
    if (idx - start) % every:
        idx += 1; continue
    vis, rec = f.copy(), []
    # existing tracks first
    for k in sorted(tracks):
        t = tracks[k]
        pcx = t["cx"] + t["vx"]
        m = segment(f, pcx, t["cy"], t["r"])
        kept = False
        if m is None or m.sum() < 1500 or solidity(m) < .93 or m.sum() > 1.35 * t["mask"].sum() + 8000:
            m, kept = shift(t["mask"], t["vx"]), True           # bad frame: carry the last good mask
        ys, xs = np.nonzero(m)
        if not len(xs) or xs.min() > W - 25:
            del tracks[k]; continue
        (cx, cy), rad = cv2.minEnclosingCircle(np.column_stack([xs, ys])[::37].astype(np.float32))
        cx = pcx if kept else float(cx)
        t.update(mask=m, vx=.7 * t["vx"] + .3 * (cx - t["cx"]), cx=cx, cy=float(cy), r=float(rad))
        rec.append((k, int(m.sum()), kept))
    # the seed opens a track only at the left edge, and not on top of a known egg
    for cx, cy, rad in seed_circles(f):
        if cx > 330: continue
        ix, iy = int(np.clip(cx, 0, W-1)), int(np.clip(cy, 0, H-1))
        if any(t["mask"][iy, ix] or abs(cx - t["cx"]) < 200 for t in tracks.values()): continue
        m = segment(f, cx, cy, rad)
        if m is None or m.sum() < 1500 or solidity(m) < .9: continue
        k, next_id = next_id, next_id + 1
        ys, xs = np.nonzero(m)
        tracks[k] = dict(mask=m, cx=float(xs.mean()), cy=cy, r=rad, vx=2.0)
        rec.append((k, int(m.sum()), False))
    for k, t in tracks.items():
        m, col = t["mask"], LABEL.get(k, (0, 255, 255))
        vis[m] = (vis[m] * (1 - ALPHA) + np.array(col) * ALPHA).astype(np.uint8)
        cs, _ = cv2.findContours(m.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        cv2.drawContours(vis, cs, -1, col, 3, cv2.LINE_AA)
    log.append({"frame": idx, "t": round(idx / fps, 2), "eggs": rec})
    cv2.imwrite(f"{out}/f{idx:05d}.jpg", vis, [cv2.IMWRITE_JPEG_QUALITY, 93])
    idx += 1
json.dump(log, open(f"{out}/log.json", "w"))
print("frames", len(log), "ids opened", next_id - 1)
