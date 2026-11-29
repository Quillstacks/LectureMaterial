"""Farm rung: a chat with an LLM over a farm's own sensor tables.
A MOCKUP. The exchanges and every number are example data, written for the slide; no model
or database ran. The arithmetic does hold: 3.6 t at 0.9 t a day is 4 days, 1900 - 1400 = 500.
usage: farm_llm_clip.py <SourceSansPro-Regular.otf> <out.mp4>"""
import subprocess, sys
from PIL import Image, ImageDraw, ImageFont

font_path, out = sys.argv[1:3]
W, H, FPS, SS = 1024, 960, 30, 2                 # drawn at 2x so the bubbles are smooth
VISIBLE = int(H * 790 / 900)                     # the slide footer hides the rest
BG, FG, DIM = (22, 23, 27), (242, 242, 242), (154, 154, 154)
RED, CARD = (226, 0, 26), (42, 44, 51)
TEXT = ImageFont.truetype(font_path, 32 * SS)
NOTE = ImageFont.truetype(font_path, 23 * SS)
LINE, NOTE_H, PAD, MARGIN, MAXW = 41, 30, 18, 36, 860

CHAT = [
    ("Wie voll sind die Silos?", "silo_levels, feed_use",
     "Silo 1 ist bei 62~%. Silo 2 ist bei 18~%, also 3,6~t. Bei 0,9~t am Tag ist es am Freitag leer."),
    ("Reicht der Diesel für die Ernte?", "tank_level, harvest_plan",
     "Nein. Die Ernte braucht etwa 1900~L, im Tank sind 1400~L. Es fehlen 500~L."),
    ("Und der Milchtank?", "milk_tank",
     "3,8~°C und zu 62~% voll. Abholung ist morgen um 07:00~Uhr."),
]

measure = ImageDraw.Draw(Image.new("RGB", (8, 8)))
def wrap(text, font, width):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if measure.textlength(t.replace('~', ' '), font=font) / SS <= width: cur = t
        else: lines.append(cur); cur = w
    return lines + [cur]
def width_of(lines): return max(measure.textlength(l.replace('~', ' '), font=TEXT) for l in lines) / SS

# lay the chat out first, then share the free height out evenly
items = []
for q, note, a in CHAT:
    ql = wrap(q, TEXT, MAXW - 2 * PAD); al = wrap(a, TEXT, MAXW - 2 * PAD)
    items.append(dict(q=ql, note=note, a=al,
                      qh=len(ql) * LINE + 2 * PAD, ah=NOTE_H + len(al) * LINE + 2 * PAD))
used = sum(i["qh"] + i["ah"] for i in items)
inner = 12                                        # question to its answer
gap = (VISIBLE - 2 * MARGIN - used - inner * len(items)) / (len(items) - 1)
y = MARGIN
for it in items:
    it["qy"] = y; it["ay"] = y + it["qh"] + inner; y = it["ay"] + it["ah"] + gap

ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                       "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "20", "-preset", "slow",
                       "-pix_fmt", "yuv420p", "-an", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
canvas = Image.new("RGB", (W * SS, H * SS), BG)
d = ImageDraw.Draw(canvas)
def emit(n=1):
    data = canvas.resize((W, H), Image.LANCZOS).tobytes()
    for _ in range(int(n)): ff.stdin.write(data)
def bubble(x0, y0, x1, y1, col):
    d.rounded_rectangle([x0 * SS, y0 * SS, x1 * SS, y1 * SS], radius=22 * SS, fill=col)
def text(x, y, s, font=TEXT, col=FG):
    d.text((x * SS, y * SS), s.replace('~', ' '), font=font, fill=col)   # ~ keeps a number with its unit

emit(FPS * 0.6)
for it in items:
    # the question appears whole, as a sent message does
    w = width_of(it["q"]) + 2 * PAD
    bubble(W - MARGIN - w, it["qy"], W - MARGIN, it["qy"] + it["qh"], RED)
    for k, l in enumerate(it["q"]):
        text(W - MARGIN - w + PAD, it["qy"] + PAD - 4 + k * LINE, l)
    emit(FPS * 0.5)
    # three dots while it reads the tables, then the answer streams word by word
    aw = max(width_of(it["a"]), measure.textlength(it["note"], font=NOTE) / SS) + 2 * PAD
    x0, ay, ah = MARGIN, it["ay"], it["ah"]
    bubble(x0, ay, x0 + aw, ay + ah, CARD)
    for t in range(int(FPS * 0.9)):
        bubble(x0, ay, x0 + aw, ay + ah, CARD)
        for k in range(3):
            on = (t // 7) % 3 == k
            cx = (x0 + PAD + 8 + k * 24) * SS; cy = (ay + PAD + 12) * SS; r = 6 * SS
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=FG if on else DIM)
        emit()
    bubble(x0, ay, x0 + aw, ay + ah, CARD)
    text(x0 + PAD, ay + PAD - 4, it["note"], NOTE, DIM)
    emit(FPS * 0.3)
    for k, l in enumerate(it["a"]):
        ly = ay + PAD - 4 + NOTE_H + k * LINE; shown = ""
        for word in l.split():
            shown = (shown + " " + word).strip()
            text(x0 + PAD, ly, shown); emit(3)
    emit(FPS * 1.1)
emit(FPS * 3)
ff.stdin.close(); ff.wait()
print("gap", round(gap), "bottom", round(y - gap), "visible", VISIBLE)
