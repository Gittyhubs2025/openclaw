"""
Classroom Transformation Video
Generates a 6-scene MP4 depicting an abandoned classroom being repaired
into a calm learning space for self-understanding.
"""

import math
import os

import imageio.v3 as iio
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1280, 720
FPS = 24
HOLD_SEC = 3       # seconds each scene is held
FADE_SEC = 1.2     # crossfade duration in seconds
HOLD_F = int(HOLD_SEC * FPS)
FADE_F = int(FADE_SEC * FPS)

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_PATH = os.path.join(OUT_DIR, "classroom_transformation.mp4")


# ── colour palettes ──────────────────────────────────────────────────────────

def lerp_color(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def gradient(draw, y0, y1, c0, c1):
    for y in range(y0, y1):
        t = (y - y0) / max(y1 - y0 - 1, 1)
        draw.line([(0, y), (W, y)], fill=lerp_color(c0, c1, t))


# ── shared drawing helpers ────────────────────────────────────────────────────

def draw_floor(draw, floor_y, color=(120, 90, 60)):
    draw.rectangle([(0, floor_y), (W, H)], fill=color)


def draw_window(draw, x, y, w, h, light=(220, 210, 180), frame=(80, 60, 40), dirty=False):
    # glass
    glass = light if not dirty else lerp_color(light, (100, 90, 70), 0.6)
    draw.rectangle([(x, y), (x + w, y + h)], fill=glass)
    # cross frame
    draw.rectangle([(x, y), (x + w, y + 4)], fill=frame)
    draw.rectangle([(x, y + h - 4), (x + w, y + h)], fill=frame)
    draw.rectangle([(x, y), (x + 4, y + h)], fill=frame)
    draw.rectangle([(x + w - 4, y), (x + w, y + h)], fill=frame)
    mid_x, mid_y = x + w // 2, y + h // 2
    draw.rectangle([(mid_x - 2, y), (mid_x + 2, y + h)], fill=frame)
    draw.rectangle([(x, mid_y - 2), (x + w, mid_y + 2)], fill=frame)


def draw_desk(draw, cx, cy, w=140, h=70, color=(160, 110, 60), leg_color=(120, 80, 40)):
    # legs
    for dx in [-w // 2 + 10, w // 2 - 10]:
        draw.rectangle([(cx + dx - 4, cy + h // 2), (cx + dx + 4, cy + h // 2 + 40)], fill=leg_color)
    # top
    draw.rectangle([(cx - w // 2, cy - h // 2), (cx + w // 2, cy + h // 2)], fill=color)


def draw_plant(draw, cx, base_y, size=1.0):
    # pot
    pot_w, pot_h = int(30 * size), int(35 * size)
    draw.rectangle(
        [(cx - pot_w // 2, base_y - pot_h), (cx + pot_w // 2, base_y)],
        fill=(140, 90, 60),
    )
    # leaves
    leaf = (60, 130, 70)
    for angle, r in [(0, 60), (45, 50), (-45, 50), (20, 70), (-20, 70)]:
        rad = math.radians(angle - 90)
        r = int(r * size)
        ex = cx + int(math.cos(rad) * r)
        ey = base_y - pot_h + int(math.sin(rad) * r) - int(20 * size)
        draw.ellipse(
            [(ex - int(18 * size), ey - int(28 * size)), (ex + int(18 * size), ey + int(8 * size))],
            fill=leaf,
        )


def add_caption(img, text, subtitle=""):
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    # dark banner at bottom
    d.rectangle([(0, H - 90), (W, H)], fill=(0, 0, 0, 160))
    # title
    try:
        font_big = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 32)
        font_sm = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 20)
    except Exception:
        font_big = ImageFont.load_default()
        font_sm = font_big
    bbox = d.textbbox((0, 0), text, font=font_big)
    tw = bbox[2] - bbox[0]
    d.text(((W - tw) // 2, H - 80), text, font=font_big, fill=(255, 240, 210, 255))
    if subtitle:
        sbbox = d.textbbox((0, 0), subtitle, font=font_sm)
        sw = sbbox[2] - sbbox[0]
        d.text(((W - sw) // 2, H - 38), subtitle, font=font_sm, fill=(200, 195, 180, 220))
    return Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")


# ── scene generators ──────────────────────────────────────────────────────────

def scene1_abandoned():
    img = Image.new("RGB", (W, H))
    draw = ImageDraw.Draw(img)
    # gloomy sky through grimy windows
    gradient(draw, 0, H, (45, 40, 38), (25, 22, 20))
    # floor
    draw_floor(draw, 480, (55, 45, 38))
    # grimy windows (dim)
    for wx in [120, 520, 920]:
        draw_window(draw, wx, 80, 240, 320, light=(120, 110, 90), frame=(60, 45, 30), dirty=True)
    # cracked walls texture lines
    for i in range(0, W, 80):
        draw.line([(i, 0), (i + 20, 480)], fill=(35, 30, 28), width=1)
    # peeling paint patches
    for px, py in [(200, 200), (600, 150), (900, 300), (400, 380)]:
        draw.ellipse([(px - 30, py - 20), (px + 30, py + 20)], fill=(38, 32, 28))
    # overturned/broken desks
    draw.rectangle([(150, 440), (350, 490)], fill=(80, 55, 35))
    draw.rectangle([(160, 490), (180, 540)], fill=(70, 48, 30))
    draw.rectangle([(330, 490), (350, 540)], fill=(70, 48, 30))
    # tilted desk
    points = [(700, 430), (900, 410), (910, 470), (710, 490)]
    draw.polygon(points, fill=(75, 52, 32))
    # debris on floor
    for dx, dy in [(250, 520), (500, 505), (750, 515), (400, 530), (950, 500)]:
        draw.rectangle([(dx, dy), (dx + 40, dy + 8)], fill=(60, 48, 35))
    # dust haze overlay
    haze = Image.new("RGBA", (W, H), (80, 70, 50, 60))
    img = Image.alpha_composite(img.convert("RGBA"), haze).convert("RGB")
    img = img.filter(ImageFilter.GaussianBlur(radius=1))
    return add_caption(img, "Abandoned", "A forgotten classroom, still and silent")


def scene2_cleaning():
    img = Image.new("RGB", (W, H))
    draw = ImageDraw.Draw(img)
    # warmer light starting to show
    gradient(draw, 0, H, (90, 75, 55), (40, 32, 25))
    draw_floor(draw, 480, (70, 55, 42))
    # partially cleaned windows
    for wx in [120, 520, 920]:
        dirty = wx == 120  # leftmost still dirty
        draw_window(draw, wx, 80, 240, 320, light=(170, 155, 120) if dirty else (210, 190, 150), dirty=dirty)
    # light rays from cleaner right window
    ray = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rd = ImageDraw.Draw(ray)
    for i in range(5):
        alpha = max(0, 40 - i * 8)
        rd.polygon(
            [(1040, 80), (1160, 80), (W, 480 + i * 30), (W - 80 + i * 20, 480 + i * 30)],
            fill=(255, 230, 150, alpha),
        )
    img = Image.alpha_composite(img.convert("RGBA"), ray).convert("RGB")
    draw = ImageDraw.Draw(img)
    # stacked broken desks being cleared
    draw.rectangle([(100, 430), (280, 475)], fill=(85, 60, 38))
    draw.rectangle([(110, 475), (290, 510)], fill=(78, 55, 35))
    # broom
    draw.rectangle([(850, 350), (860, 540)], fill=(180, 140, 80))
    draw.polygon([(820, 500), (895, 500), (880, 540), (835, 540)], fill=(200, 160, 100))
    # dust cloud
    for i in range(3):
        cx2, cy2 = 800 + i * 30, 490 - i * 15
        dust = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dd = ImageDraw.Draw(dust)
        dd.ellipse([(cx2 - 30, cy2 - 20), (cx2 + 30, cy2 + 20)], fill=(180, 165, 130, 60 - i * 15))
        img = Image.alpha_composite(img.convert("RGBA"), dust).convert("RGB")
    draw = ImageDraw.Draw(img)
    # remaining debris half-cleared
    for dx, dy in [(500, 510), (600, 518)]:
        draw.rectangle([(dx, dy), (dx + 40, dy + 8)], fill=(60, 48, 35))
    # amber dust particles
    for px, py in [(500, 300), (600, 250), (700, 350), (800, 280), (900, 320)]:
        draw.ellipse([(px - 2, py - 2), (px + 2, py + 2)], fill=(220, 190, 120))
    return add_caption(img, "Clearing Begins", "Light finds its way back in")


def scene3_renovation():
    img = Image.new("RGB", (W, H))
    draw = ImageDraw.Draw(img)
    # bright daytime
    gradient(draw, 0, H, (240, 235, 225), (200, 195, 185))
    draw_floor(draw, 480, (210, 195, 175))
    # new clean windows letting in full light
    for wx in [120, 520, 920]:
        draw_window(draw, wx, 80, 240, 320, light=(245, 240, 220), frame=(100, 80, 55))
    # fresh white walls
    draw.rectangle([(0, 0), (W, 480)], fill=(240, 238, 232))
    # re-draw windows on top of white wall
    for wx in [120, 520, 920]:
        draw_window(draw, wx, 80, 240, 320, light=(245, 240, 220), frame=(100, 80, 55))
    # new wooden flooring planks
    draw_floor(draw, 480, (185, 145, 95))
    for plank_x in range(0, W, 120):
        draw.rectangle([(plank_x, 480), (plank_x + 2, H)], fill=(160, 120, 75))
    draw.line([(0, 480), (W, 480)], fill=(140, 105, 65), width=3)
    # paint bucket and roller
    draw.rectangle([(1100, 430), (1155, 490)], fill=(200, 200, 210))
    draw.rectangle([(1110, 400), (1145, 435)], fill=(180, 180, 190))
    draw.rectangle([(1095, 395), (1165, 405)], fill=(160, 160, 170))
    # roller on stick
    draw.rectangle([(900, 300), (910, 490)], fill=(160, 130, 80))
    draw.rectangle([(885, 290), (930, 320)], fill=(220, 220, 230))
    # scaffolding bar
    draw.rectangle([(0, 160), (W, 168)], fill=(150, 130, 100))
    for sx in range(0, W, 200):
        draw.rectangle([(sx, 0), (sx + 8, 480)], fill=(140, 120, 90))
    # fresh paint sheen on wall - subtle highlight
    sheen = Image.new("RGBA", (W, H), (255, 255, 255, 20))
    img = Image.alpha_composite(img.convert("RGBA"), sheen).convert("RGB")
    return add_caption(img, "Renovation Underway", "Fresh walls, new beginnings")


def scene4_arranging():
    img = Image.new("RGB", (W, H))
    draw = ImageDraw.Draw(img)
    # soft sage green walls
    gradient(draw, 0, H, (195, 210, 195), (170, 185, 170))
    # pale floor
    draw_floor(draw, 480, (210, 185, 145))
    for plank_x in range(0, W, 120):
        draw.rectangle([(plank_x, 480), (plank_x + 2, H)], fill=(190, 165, 125))
    # tall clean windows with warm light
    for wx in [130, 930]:
        draw_window(draw, wx, 60, 220, 360, light=(250, 240, 210), frame=(110, 85, 55))
    # desks arranged in circle
    circle_cx, circle_cy = 640, 380
    for i in range(6):
        angle = math.radians(i * 60)
        dx = circle_cx + int(math.cos(angle) * 220)
        dy = circle_cy + int(math.sin(angle) * 110)
        draw_desk(draw, dx, dy, w=120, h=60, color=(175, 130, 75), leg_color=(140, 100, 55))
    # single corner plant
    draw_plant(draw, 60, H - 20, size=1.2)
    # soft natural light overlay
    light = Image.new("RGBA", (W, H), (255, 245, 220, 25))
    img = Image.alpha_composite(img.convert("RGBA"), light).convert("RGB")
    return add_caption(img, "A Space Takes Shape", "Desks arranged for reflection")


def scene5_warmth():
    img = Image.new("RGB", (W, H))
    draw = ImageDraw.Draw(img)
    # warm cream walls
    gradient(draw, 0, H, (235, 225, 205), (210, 200, 180))
    draw_floor(draw, 480, (195, 165, 120))
    for plank_x in range(0, W, 120):
        draw.rectangle([(plank_x, 480), (plank_x + 2, H)], fill=(175, 148, 105))
    # windows with golden afternoon light
    for wx in [100, 900]:
        draw_window(draw, wx, 55, 230, 370, light=(255, 235, 180), frame=(105, 80, 50))
    # window light pool on floor
    light_pool = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    lp = ImageDraw.Draw(light_pool)
    lp.ellipse([(80, 460), (380, 560)], fill=(255, 230, 150, 50))
    lp.ellipse([(880, 460), (1180, 560)], fill=(255, 230, 150, 50))
    img = Image.alpha_composite(img.convert("RGBA"), light_pool).convert("RGB")
    draw = ImageDraw.Draw(img)
    # meditation cushions in circle on floor
    for i in range(5):
        angle = math.radians(i * 72)
        cx2 = 640 + int(math.cos(angle) * 150)
        cy2 = 530 + int(math.sin(angle) * 60)
        colors = [(180, 100, 80), (100, 150, 120), (180, 150, 80), (120, 100, 160), (80, 130, 160)]
        draw.ellipse([(cx2 - 35, cy2 - 20), (cx2 + 35, cy2 + 20)], fill=colors[i])
    # plants on windowsills
    draw_plant(draw, 210, 410, size=0.8)
    draw_plant(draw, 1010, 410, size=0.8)
    draw_plant(draw, 60, H - 30, size=1.3)
    draw_plant(draw, 1220, H - 30, size=1.3)
    # Edison bulb lamp suggestion
    draw.ellipse([(630, 90), (650, 115)], fill=(255, 240, 160))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([(590, 60), (690, 150)], fill=(255, 230, 120, 40))
    img = Image.alpha_composite(img.convert("RGBA"), glow).convert("RGB")
    # low bookshelves
    draw = ImageDraw.Draw(img)
    draw.rectangle([(380, 460), (900, 490)], fill=(150, 110, 65))
    draw.rectangle([(380, 450), (900, 462)], fill=(165, 125, 75))
    # books (colorful spines)
    book_colors = [(180, 80, 60), (60, 120, 160), (80, 150, 80), (160, 130, 50), (120, 70, 150)]
    for bi, bc in enumerate(book_colors):
        bx = 400 + bi * 90
        draw.rectangle([(bx, 415), (bx + 60, 460)], fill=bc)
    return add_caption(img, "Warmth & Mindfulness", "Light, life, and quiet intention")


def scene6_transformed():
    img = Image.new("RGB", (W, H))
    draw = ImageDraw.Draw(img)
    # luminous warm white walls
    gradient(draw, 0, H, (250, 245, 235), (230, 225, 210))
    draw_floor(draw, 490, (200, 170, 125))
    for plank_x in range(0, W, 100):
        draw.rectangle([(plank_x, 490), (plank_x + 2, H)], fill=(180, 150, 108))
    # large windows, glowing golden
    for wx in [80, 890]:
        draw_window(draw, wx, 40, 260, 400, light=(255, 245, 200), frame=(100, 78, 48))
    # golden light pools on floor
    for lx, ly in [(80, 490), (890, 490)]:
        for radius, alpha in [(200, 30), (150, 20), (100, 12)]:
            glow2 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            gd2 = ImageDraw.Draw(glow2)
            gd2.ellipse(
                [(lx - radius + 130, ly - radius // 3), (lx + radius + 130, ly + radius // 3 + 80)],
                fill=(255, 235, 150, alpha),
            )
            img = Image.alpha_composite(img.convert("RGBA"), glow2).convert("RGB")
    draw = ImageDraw.Draw(img)
    # journals open on desks
    for jx, jy in [(420, 390), (700, 370), (900, 395)]:
        draw_desk(draw, jx, jy, w=130, h=65, color=(190, 148, 90))
        # open journal
        draw.rectangle([(jx - 40, jy - 28), (jx + 40, jy + 15)], fill=(248, 244, 235))
        draw.line([(jx, jy - 28), (jx, jy + 15)], fill=(200, 180, 150), width=2)
    # single candle centre foreground
    cx2, cy2 = 640, 480
    draw.rectangle([(cx2 - 6, cy2 - 50), (cx2 + 6, cy2)], fill=(240, 230, 200))
    draw.polygon([(cx2, cy2 - 60), (cx2 - 5, cy2 - 50), (cx2 + 5, cy2 - 50)], fill=(255, 210, 80))
    candle_glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cg = ImageDraw.Draw(candle_glow)
    cg.ellipse([(cx2 - 60, cy2 - 90), (cx2 + 60, cy2 + 20)], fill=(255, 230, 100, 35))
    img = Image.alpha_composite(img.convert("RGBA"), candle_glow).convert("RGB")
    draw = ImageDraw.Draw(img)
    # abundant plants
    draw_plant(draw, 55, H - 20, size=1.5)
    draw_plant(draw, 1225, H - 20, size=1.5)
    draw_plant(draw, 200, 430, size=1.0)
    draw_plant(draw, 1080, 430, size=1.0)
    # soft dreamy glow over whole scene
    dream = Image.new("RGBA", (W, H), (255, 248, 220, 30))
    img = Image.alpha_composite(img.convert("RGBA"), dream).convert("RGB")
    img = img.filter(ImageFilter.GaussianBlur(radius=0.5))
    return add_caption(img, "A Sanctuary for Self-Understanding", "Still. Curious. Whole.")


# ── crossfade ─────────────────────────────────────────────────────────────────

def crossfade(a, b, frames):
    a_arr = np.array(a)
    b_arr = np.array(b)
    for i in range(frames):
        t = i / frames
        yield (a_arr * (1 - t) + b_arr * t).astype(np.uint8)


# ── main ──────────────────────────────────────────────────────────────────────

def main():
    print("Rendering scenes...")
    scenes = [
        scene1_abandoned(),
        scene2_cleaning(),
        scene3_renovation(),
        scene4_arranging(),
        scene5_warmth(),
        scene6_transformed(),
    ]

    print(f"Assembling video → {OUT_PATH}")
    with iio.imopen(OUT_PATH, "w", plugin="pyav") as writer:
        writer.init_video_stream("libx264", fps=FPS)

        for idx, scene in enumerate(scenes):
            arr = np.array(scene)
            # hold scene
            for _ in range(HOLD_F):
                writer.write_frame(arr)
            # crossfade to next
            if idx < len(scenes) - 1:
                for frame in crossfade(scene, scenes[idx + 1], FADE_F):
                    writer.write_frame(frame)

        # hold final scene a bit longer
        final = np.array(scenes[-1])
        for _ in range(HOLD_F):
            writer.write_frame(final)

    size_kb = os.path.getsize(OUT_PATH) // 1024
    print(f"Done. {OUT_PATH}  ({size_kb} KB)")


if __name__ == "__main__":
    main()
