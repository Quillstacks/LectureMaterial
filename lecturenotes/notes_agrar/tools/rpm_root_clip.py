"""Orbit rung: Mark's RPM turning, beside a soil root image with a segmentation mask.
RPM: parts from Prof/Research/RPM placed as in print/tools/assemble.py, rotation axes from the
print README (x outer, y platform, crossing at z = 2.5 mm). Sped up, not a real control run.
The grey block on the platform stands in for a regolith sample: illustrative.
Roots: RootDetector sample photo. Mask: white top-hat plus shape filter, made for this slide,
not that project's model output, and the photo is ordinary soil, not regolith.
usage: rpm_root_clip.py <RPM dir> <root.tiff> <workdir> [test]"""
import os, sys, math, shutil
import numpy as np, mujoco, cv2
rpm, tiff, work = sys.argv[1:4]
TEST = len(sys.argv) > 4
W, H, PANEL, GAP, VIS, FPS, T = 1024, 960, 508, 8, 842, 30, 12.0
BG = (22, 23, 27)
P = f"{rpm}/print"; REF = f"{rpm}/reference/coreelectronics-rpm/STL"
run = os.path.join(work, "mj"); shutil.rmtree(run, ignore_errors=True); os.makedirs(run)
for src, dst in [(f"{P}/01_outer_frame.stl", "outer.stl"), (f"{REF}/Inner Frame.stl", "inner.stl"),
                 (f"{P}/03_experiment_platform.stl", "plat.stl"), (f"{REF}/Spur Gear - Large Outer.stl", "gout.stl"),
                 (f"{REF}/Spur Gear - Large Inner.stl", "gin.stl"), (f"{REF}/End Cap.stl", "cap.stl")]:
    shutil.copy(src, os.path.join(run, dst))
def stl_bounds(p):
    d = np.fromfile(p, dtype=np.uint8); n = int.from_bytes(d[80:84].tobytes(), "little")
    v = d[84:84 + n * 50].reshape(n, 50)[:, 12:48].copy().view("<f4").reshape(-1, 3)
    return v.min(0), v.max(0)
g0, _ = stl_bounds(f"{run}/gout.stl")                          # assemble.py placements
g1 = stl_bounds(f"{run}/gin.stl")
c1 = stl_bounds(f"{run}/cap.stl")
gout_t = (-75.87 - g0[0], 0, 2.5)
# inner gear turned 90 deg about z: its y extent becomes the old x extent
gin_t = (0, 67.0 - g1[1][0], 2.5)
# end cap turned -90 deg about x: new y = old z
cap_t = (0, -63.5 - c1[1][2], 2.5)
mm = lambda t: " ".join(f"{a / 1000:.6f}" for a in t)
Z90 = "0.707107 0 0 0.707107"; XM90 = "0.707107 -0.707107 0 0"
open(f"{run}/rpm.xml", "w").write(f'''<mujoco><compiler angle="radian" meshdir="."/>
<visual><headlight diffuse="0.5 0.5 0.5" ambient="0.35 0.35 0.35" specular="0.15 0.15 0.15"/><global offwidth="1600" offheight="1200"/></visual>
<asset><texture type="skybox" builtin="flat" rgb1="0.086 0.09 0.106" rgb2="0.086 0.09 0.106" width="16" height="96"/>
<mesh name="outer" file="outer.stl" scale=".001 .001 .001"/><mesh name="inner" file="inner.stl" scale=".001 .001 .001"/>
<mesh name="plat" file="plat.stl" scale=".001 .001 .001"/><mesh name="gout" file="gout.stl" scale=".001 .001 .001"/>
<mesh name="gin" file="gin.stl" scale=".001 .001 .001"/><mesh name="cap" file="cap.stl" scale=".001 .001 .001"/>
<material name="blue" rgba="0.20 0.36 0.66 1" specular="0.5" shininess="0.6"/>
<material name="silver" rgba="0.72 0.74 0.77 1" specular="0.5" shininess="0.6"/>
<material name="light" rgba="0.55 0.72 0.85 1" specular="0.5" shininess="0.6"/>
<material name="grey" rgba="0.47 0.50 0.54 1" specular="0.5" shininess="0.6"/>
<material name="regolith" rgba="0.58 0.56 0.52 1" specular="0.05" shininess="0.05"/></asset>
<default><geom contype="0" conaffinity="0"/></default>
<worldbody><light pos="0.3 -0.5 0.6" dir="-0.3 0.5 -0.6" directional="true" diffuse="0.5 0.5 0.5" castshadow="false"/>
<body name="root" quat="0.707107 0.707107 0 0">
  <geom type="mesh" mesh="outer" material="blue"/>
  <body name="in"><joint name="a" type="hinge" axis="1 0 0" pos="0 0 0.0025"/>
    <geom type="mesh" mesh="inner" material="silver"/><geom type="mesh" mesh="gout" material="grey" pos="{mm(gout_t)}"/>
    <body name="pl"><joint name="b" type="hinge" axis="0 1 0" pos="0 0 0.0025"/>
      <geom type="mesh" mesh="plat" material="light"/><geom type="mesh" mesh="gin" material="grey" pos="{mm(gin_t)}" quat="{Z90}"/>
      <geom type="mesh" mesh="cap" material="grey" pos="{mm(cap_t)}" quat="{XM90}"/>
      <geom type="box" size="0.021 0.021 0.009" pos="0 0 0.0025" material="regolith"/>
    </body></body></body></worldbody></mujoco>''')
m = mujoco.MjModel.from_xml_path(f"{run}/rpm.xml"); d = mujoco.MjData(m)
ja, jb = m.joint("a").qposadr[0], m.joint("b").qposadr[0]
r = mujoco.Renderer(m, VIS, PANEL)
cam = mujoco.MjvCamera(); cam.lookat[:] = [0, 0, 0]; cam.distance = 0.40; cam.azimuth, cam.elevation = 118, -14
def pose(t):      # both periodic in T, so the loop closes; the wobble keeps it from looking mechanical
    u = 2 * math.pi * t / T
    d.qpos[ja] = u + 0.5 * math.sin(2 * u)
    d.qpos[jb] = -2 * u + 0.7 * math.sin(3 * u + 1)
    mujoco.mj_forward(m, d)

# root panel: the photo region that holds the visible roots
img = cv2.imread(tiff, cv2.IMREAD_COLOR)
crop = img[60:1880, 960:2058]                   # the darkest part of the photo, unbrightened
crop = cv2.resize(crop, (PANEL, VIS), interpolation=cv2.INTER_AREA)
g = cv2.createCLAHE(2.0, (8, 8)).apply(cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY))
g = cv2.GaussianBlur(g, (0, 0), 1.0)
hat = cv2.morphologyEx(g, cv2.MORPH_TOPHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11)))
_, b = cv2.threshold(hat, 30, 255, cv2.THRESH_BINARY)
n, lab, st, _ = cv2.connectedComponentsWithStats(b, connectivity=8)
mask = np.zeros(b.shape, bool)
for i in range(1, n):
    x, y, w, h, a = st[i]
    if max(w, h) >= 40 and a / (w * h + 1) < 0.45:     # long and thin, not a bright pebble
        mask |= lab == i
mask = cv2.dilate(mask.astype(np.uint8), np.ones((2, 2), np.uint8)).astype(bool)
RED = np.array((26, 0, 226), float)
def compose(i):
    t = i / FPS; pose(t)
    r.update_scene(d, cam, mujoco.MjvOption()); top = r.render()[..., ::-1]
    # the mask fades in and out once per loop
    a = 0.85 * min(1, max(0, min((t - 1.5) / 1.5, (T - 1 - t) / 1.5)))
    low = crop.astype(float); low[mask] = low[mask] * (1 - a) + RED * a
    f = np.full((H, W, 3), BG[::-1], np.uint8)
    f[:VIS, :PANEL] = top; f[:VIS, PANEL + GAP:] = low.astype(np.uint8)
    return f
os.makedirs(f"{work}/frames", exist_ok=True)
if TEST:
    cv2.imwrite(f"{work}/test.jpg", np.vstack([compose(60)[:VIS], compose(150)[:VIS]]))
else:
    for i in range(int(T * FPS)): cv2.imwrite(f"{work}/frames/f{i:04d}.jpg", compose(i), [cv2.IMWRITE_JPEG_QUALITY, 94])
print("mask px", int(mask.sum()), "share", round(float(mask.mean()), 4))
