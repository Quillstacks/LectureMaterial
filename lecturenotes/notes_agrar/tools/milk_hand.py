"""Machine rung: left Amazing Hand with Mark's custom palm, squeezing finger by finger.
Motion is the upstream MuJoCo model, motors as in hand_teleop.py (motor1 = flex,
motor2 = -flex). Finger 4 is the thumb, which stops at about 12 degrees against the
index block (palm shield README). Shield contact is off, so the close is the commanded
angle, not a contact result. Parts follow Mark's print: grey palm and top shell, yellow
finger skins over orange fingers, blue servo holders; the tones and the gloss are for the slide.

usage (Python with mujoco and cv2, e.g. AmazingHand/Demo/.venv):
  milk_hand.py <AH_Left/mjcf> <dir with palm_shield_v26.stl, top_shell_pla_v3.stl> <workdir>
then encode <workdir>/frames with ffmpeg, see SOURCES.md"""
import re, os, sys, math, shutil
import numpy as np, mujoco, cv2
mjcf, palm, work = sys.argv[1:4]
run = os.path.join(work, "mjcf")
shutil.rmtree(run, ignore_errors=True); shutil.copytree(mjcf, run)
for f in ("palm_shield_v26.stl", "top_shell_pla_v3.stl"):
    shutil.copy(os.path.join(palm, f), os.path.join(run, "assets", f))

ORANGE, BLUE, CREAM = "0.96 0.55 0.20 1", "0.30 0.58 0.86 1", "0.95 0.90 0.79 1"
YELLOW = "0.99 0.81 0.27 1"
GLOSS = 'specular="0.6" shininess="0.75"'
COLOUR = {"distal_shell_material": YELLOW, "proximal_shell_material": YELLOW,
          "distal_material": ORANGE, "proximal_material": ORANGE,
          "finger_frame_1_material": BLUE, "finger_frame_2_material": BLUE,
          "link_material": CREAM, "gimbal_material": CREAM, "custom_servo_horn_material": CREAM}
src = open(os.path.join(run, "robot.xml")).read()
for name, rgba in COLOUR.items():
    src, n = re.subn(rf'<material name="{name}" rgba="[^"]+"', f'<material name="{name}" rgba="{rgba}" {GLOSS}', src)
    assert n == 1, name
src = src.replace("<asset>", '''<asset>
    <mesh name="palm_shield" file="palm_shield_v26.stl" scale="0.001 0.001 0.001"/>
    <mesh name="top_shell" file="top_shell_pla_v3.stl" scale="0.001 0.001 0.001"/>
    <material name="pla_palm" rgba="0.37 0.38 0.39 1" specular="0.6" shininess="0.75"/>
    <material name="pla_top" rgba="0.32 0.33 0.34 1" specular="0.6" shininess="0.75"/>''', 1)
# milking pose: thumb side (-y) up, fingers (+z) toward +x, palm (+x) toward -y, so the
# fingers press down the row from top to bottom
src, n = re.subn(r'(<body name="l_wrist_interface" pos="0 0 0" quat=")1 0 0 0', r'\g<1>0.5 -0.5 0.5 -0.5', src)
assert n == 1
src = re.sub(r'(<body name="l_wrist_interface"[^>]*>)', r'''\1
      <geom type="mesh" mesh="palm_shield" material="pla_palm" contype="0" conaffinity="0" group="2"/>
      <geom type="mesh" mesh="top_shell" material="pla_top" contype="0" conaffinity="0" group="2"/>''', src, 1)
open(os.path.join(run, "robot_ms.xml"), "w").write(src)
open(os.path.join(run, "scene_clip.xml"), "w").write('''<mujoco model="scene"><include file="robot_ms.xml"/>
<visual><headlight diffuse="0.45 0.45 0.45" ambient="0.35 0.35 0.35" specular="0.1 0.1 0.1"/>
<global offwidth="1600" offheight="1500"/></visual>
<asset><texture type="skybox" builtin="flat" rgb1="0.086 0.09 0.106" rgb2="0.086 0.09 0.106" width="16" height="96"/></asset>
<worldbody><light pos="0.4 -0.4 0.6" dir="-0.4 0.4 -0.6" directional="true" diffuse="0.5 0.5 0.5" castshadow="false"/></worldbody>
</mujoco>''')

m = mujoco.MjModel.from_xml_path(os.path.join(run, "scene_clip.xml")); d = mujoco.MjData(m)
ids = {mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_ACTUATOR, i): i for i in range(m.nu)}
OPEN, CLOSED, TH_OPEN, TH_CLOSED = -0.35, 1.45, -0.5, math.radians(12)
T, FPS = 4.0, 30
def smooth(x): x = min(max(x, 0.), 1.); return x * x * (3 - 2 * x)
def flex(t):
    t = t % T
    start = {4: 0.1, 1: 0.5, 2: 0.85, 3: 1.2}; dur = 0.7; rel0, rel1 = 3.0, 3.8
    out = {}
    for f, s in start.items():
        c = smooth((t - s) / dur) * (1 - smooth((t - rel0) / (rel1 - rel0)))
        lo, hi = (TH_OPEN, TH_CLOSED) if f == 4 else (OPEN, CLOSED)
        out[f] = lo + (hi - lo) * c
    return out
def setctrl(t):
    for f, v in flex(t).items():
        d.ctrl[ids[f"finger{f}_motor1"]] = v
        d.ctrl[ids[f"finger{f}_motor2"]] = -v
r = mujoco.Renderer(m, 960, 1024)
opt = mujoco.MjvOption(); opt.geomgroup[:] = [1, 1, 1, 0, 0, 0]
cam = mujoco.MjvCamera(); cam.lookat[:] = [0.095, -0.015, 0.0]; cam.distance = 0.30; cam.azimuth, cam.elevation = 58, 20
FILL = 0.62                   # share of the frame the hand's whole motion may take
setctrl(0)
for _ in range(1500): mujoco.mj_step(m, d)
steps = int(round(1 / FPS / m.opt.timestep))
out = os.path.join(work, "frames"); os.makedirs(out, exist_ok=True)
n = int(T * FPS)
x0, y0, x1, y1 = 1024, 960, 0, 0
cxs, cys = [], []
for i in range(n):            # first pass: measure the hand over the whole motion
    setctrl(i / FPS)
    for _ in range(steps): mujoco.mj_step(m, d)
    if i % 4 == 0:
        r.update_scene(d, cam, opt); im = r.render().astype(int)
        ys, xs = np.nonzero(np.abs(im - im[0, 0]).sum(axis=2) > 24)
        x0, y0, x1, y1 = min(x0, xs.min()), min(y0, ys.min()), max(x1, xs.max()), max(y1, ys.max())
        cxs.append(xs.mean()); cys.append(ys.mean())
# centre the hand's mass over the motion, so a raised finger does not push the fist off
# centre: shift the look-at along the view plane, then zoom to FILL
c = r.scene.camera[0]; up = np.array(c.up); fw = np.array(c.forward); right = np.cross(fw, up)
mpp = 2 * cam.distance * math.tan(math.radians(m.vis.global_.fovy / 2)) / 960
# the slide footer covers the bottom 110 of the strip's 900 units, so the centre people
# see is at 395/900 of the clip's height, not at half of it
cam.lookat[:] += right * (np.mean(cxs) - 512) * mpp - up * (np.mean(cys) - 960 * 395 / 900) * mpp
cam.distance *= max((x1 - x0) / 1024, (y1 - y0) / 960) / FILL
print("motion bbox", x0, y0, x1, y1)
for i in range(n):            # second pass closes the loop
    setctrl(i / FPS)
    for _ in range(steps): mujoco.mj_step(m, d)
    r.update_scene(d, cam, opt)
    cv2.imwrite(f"{out}/f{i:04d}.png", r.render()[..., ::-1])
print("frames", n)
