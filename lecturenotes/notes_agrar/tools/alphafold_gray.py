"""Gene rung: the official AlphaFold clip on the slide's grey instead of white.
White is treated as transparency and composited over the slide grey, so the edges stay clean.
Below the proteins (labels and legend) dark text is flipped to light so it stays readable.
usage: alphafold_gray.py <indir of RGB frames> <outdir>"""
import sys, os, glob
import numpy as np, cv2
src, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True)
BG = np.array((27, 23, 22), np.float32)         # BGR of the slide's card colour
for f in sorted(glob.glob(src + "/*.png")):
    im = cv2.imread(f).astype(np.float32) / 255
    H = im.shape[0]
    alpha = 1 - im.min(axis=2)
    a = np.maximum(alpha, 1e-3)[..., None]
    col = np.clip((im - (1 - a)) / a, 0, 1) * 255
    labels = np.arange(H) > 0.57 * H
    sat = col.max(axis=2) - col.min(axis=2)
    flip = (sat < 90) & labels[:, None]
    col[flip] = 240                              # labels, light on grey
    res = col * alpha[..., None] + BG * (1 - alpha[..., None])
    cv2.imwrite(os.path.join(out, os.path.basename(f)), np.clip(res, 0, 255).astype(np.uint8))
print("done")
