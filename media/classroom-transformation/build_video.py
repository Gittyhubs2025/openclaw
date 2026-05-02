"""
Classroom Transformation Video — improved graphics
6 scenes with 1-point perspective, atmospheric lighting, rich textures.
"""

import math
import os
import random

import imageio.v3 as iio
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1280, 720
FPS = 24
HOLD_SEC = 3.5
FADE_SEC = 1.5
HOLD_F = int(HOLD_SEC * FPS)
FADE_F = int(FADE_SEC * FPS)

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_PATH = os.path.join(OUT_DIR, "classroom_transformation.mp4")

# vanishing point
VP = (W // 2, int(H * 0.42))
FLOOR_Y = int(H * 0.68)
CEIL_Y = int(H * 0.10)

rng = random.Random(42)


# ── helpers ───────────────────────────────────────────────────────────────────

def lerp(a, b, t):
    return a + (b - a) * t


def lerpC(c0, c1, t):
    return tuple(int(lerp(c0[i], c1[i], t)) for i in range(3))


def gradient_rect(img, x0, y0, x1, y1, c0, c1, vertical=True):
    draw = ImageDraw.Draw(img)
    if vertical:
        for y in range(y0, y1):
            t = (y - y0) / max(y1 - y0 - 1, 1)
            draw.line([(x0, y), (x1, y)], fill=lerpC(c0, c1, t))
    else:
        for x in range(x0, x1):
            t = (x - x0) / max(x1 - x0 - 1, 1)
            draw.line([(x, y0), (x, y1)], fill=lerpC(c0, c1, t))


def add_noise(img, amount=8, seed=0):
    arr = np.array(img).astype(np.int16)
    rng2 = np.random.default_rng(seed)
    noise = rng2.integers(-amount, amount + 1, arr.shape)
    return Image.fromarray(np.clip(arr + noise, 0, 255).astype(np.uint8))


def vignette(img, strength=0.55):
    arr = np.array(img).astype(np.float32)
    ys = np.linspace(-1, 1, H)
    xs = np.linspace(-1, 1, W)
    xg, yg = np.meshgrid(xs, ys)
    mask = np.clip(1.0 - strength * (xg ** 2 + yg ** 2), 0, 1)[:, :, None]
    return Image.fromarray(np.clip(arr * mask, 0, 255).astype(np.uint8))


def color_grade(img, tint=(0, 0, 0), brightness=1.0, contrast=1.0):
    arr = np.array(img).astype(np.float32)
    arr = (arr - 128) * contrast + 128 + brightness * 10
    for c in range(3):
        arr[:, :, c] += tint[c]
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


def add_caption(img, title, subtitle=""):
    out = img.copy().convert("RGBA")
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    for y in range(H - 110, H):
        alpha = int(200 * (y - (H - 110)) / 110)
        d.line([(0, y), (W, y)], fill=(0, 0, 0, alpha))
    try:
        f_big = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 36)
        f_sm = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22)
    except Exception:
        f_big = f_sm = ImageFont.load_default()
    bb = d.textbbox((0, 0), title, font=f_big)
    d.text(((W - bb[2]) // 2, H - 90), title, font=f_big, fill=(255, 245, 220, 255))
    if subtitle:
        sb = d.textbbox((0, 0), subtitle, font=f_sm)
        d.text(((W - sb[2]) // 2, H - 44), subtitle, font=f_sm, fill=(210, 200, 180, 220))
    return Image.alpha_composite(out, overlay).convert("RGB")


# ── perspective room shell ────────────────────────────────────────────────────

def draw_room_shell(img, wall_col, ceil_col, floor_col, floor_col2=None):
    d = ImageDraw.Draw(img)
    gradient_rect(img, 0, CEIL_Y, W, VP[1], ceil_col,
                  lerpC(ceil_col, (max(0, ceil_col[0]-15), max(0, ceil_col[1]-15), max(0, ceil_col[2]-15)), 1))
    gradient_rect(img, 0, VP[1], W, FLOOR_Y, wall_col,
                  lerpC(wall_col, (max(0, wall_col[0]-20), max(0, wall_col[1]-20), max(0, wall_col[2]-20)), 1))
    fc2 = floor_col2 or lerpC(floor_col, (max(0, floor_col[0]-30), max(0, floor_col[1]-30), max(0, floor_col[2]-30)), 1)
    gradient_rect(img, 0, FLOOR_Y, W, H, floor_col, fc2)
    d.polygon([(0, CEIL_Y), (VP[0] - 80, VP[1]), (VP[0] - 80, FLOOR_Y), (0, FLOOR_Y)],
              fill=lerpC(wall_col, (max(0, wall_col[0]-30), max(0, wall_col[1]-30), max(0, wall_col[2]-30)), 0.5))
    d.polygon([(W, CEIL_Y), (VP[0] + 80, VP[1]), (VP[0] + 80, FLOOR_Y), (W, FLOOR_Y)],
              fill=lerpC(wall_col, (max(0, wall_col[0]-25), max(0, wall_col[1]-25), max(0, wall_col[2]-25)), 0.4))
    d.rectangle([(0, FLOOR_Y - 8), (W, FLOOR_Y)],
                fill=lerpC(wall_col, (60, 50, 40), 0.6))


def draw_floor_planks(img, color, line_color, n_planks=8):
    d = ImageDraw.Draw(img)
    for i in range(n_planks + 1):
        t = i / n_planks
        y = int(lerp(H, FLOOR_Y, t * t))
        if FLOOR_Y < y <= H:
            xl = int(lerp(0, VP[0], 1 - t * 0.9))
            xr = int(lerp(W, VP[0], 1 - t * 0.9))
            d.line([(xl, y), (xr, y)], fill=line_color, width=1)
    for px in range(80, W, 120):
        tx = (px - VP[0]) / (W / 2)
        d.line([(px, H), (int(VP[0] + tx * 5), FLOOR_Y)], fill=line_color, width=1)


def draw_window_perspective(img, wx, wy, ww, wh, glass_col, frame_col, light_col=None):
    d = ImageDraw.Draw(img)
    if light_col:
        spill_w = ww * 2
        floor_x = wx + ww // 2
        trap = [(wx + 10, wy + wh), (wx + ww - 10, wy + wh),
                (int(floor_x + spill_w // 2), H), (int(floor_x - spill_w // 2), H)]
        spill = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        sd = ImageDraw.Draw(spill)
        sd.polygon(trap, fill=(*light_col, 35))
        img.paste(Image.alpha_composite(img.convert("RGBA"), spill).convert("RGB"))
        d = ImageDraw.Draw(img)
    d.rectangle([(wx - 4, wy - 4), (wx + ww + 4, wy + wh + 4)], fill=frame_col)
    gradient_rect(img, wx, wy, wx + ww, wy + wh, glass_col,
                  lerpC(glass_col, (255, 255, 230), 0.3))
    mx, my = wx + ww // 2, wy + wh // 2
    d = ImageDraw.Draw(img)
    d.rectangle([(mx - 4, wy), (mx + 4, wy + wh)], fill=frame_col)
    d.rectangle([(wx, my - 3), (wx + ww, my + 3)], fill=frame_col)
    d.rectangle([(wx, wy), (wx + ww, wy + 4)], fill=frame_col)
    d.rectangle([(wx, wy + wh - 4), (wx + ww, wy + wh)], fill=frame_col)
    d.rectangle([(wx, wy), (wx + 4, wy + wh)], fill=frame_col)
    d.rectangle([(wx + ww - 4, wy), (wx + ww, wy + wh)], fill=frame_col)


def draw_desk_perspective(d, cx, base_y, scale=1.0, col=(160, 118, 60), leg=(110, 78, 38)):
    w2 = int(75 * scale)
    h2 = int(18 * scale)
    leg_h = int(45 * scale)
    for lx in [cx - w2 + 12, cx + w2 - 12]:
        d.rectangle([(lx - 4, base_y), (lx + 4, base_y + leg_h)], fill=leg)
    top = [(cx - w2, base_y - h2), (cx + w2, base_y - h2),
           (cx + w2 + 6, base_y), (cx - w2 - 6, base_y)]
    d.polygon(top, fill=col)
    d.polygon([(cx - w2, base_y - h2), (cx + w2, base_y - h2),
               (cx + w2 - 4, base_y - h2 + 5), (cx - w2 + 4, base_y - h2 + 5)],
              fill=lerpC(col, (255, 255, 255), 0.25))


def draw_plant_detailed(img, cx, base_y, size=1.0, leaf_col=(50, 120, 60), pot_col=(130, 85, 55)):
    d = ImageDraw.Draw(img)
    ph = int(40 * size)
    pw = int(28 * size)
    pot_pts = [(cx - pw, base_y), (cx + pw, base_y),
               (cx + pw - 5, base_y - ph), (cx - pw + 5, base_y - ph)]
    d.polygon(pot_pts, fill=pot_col)
    d.rectangle([(cx - pw - 3, base_y - ph - 6), (cx + pw + 3, base_y - ph)],
                fill=lerpC(pot_col, (180, 140, 100), 0.4))
    for angle, r, dr in [(0, 65, 20), (55, 58, 18), (-55, 55, 16),
                          (25, 72, 22), (-25, 70, 20), (90, 45, 14), (-90, 42, 13)]:
        rad = math.radians(angle - 90)
        ri = int(r * size)
        dri = int(dr * size)
        ex = cx + int(math.cos(rad) * ri)
        ey = base_y - ph + int(math.sin(rad) * ri) - int(15 * size)
        shade = lerpC(leaf_col, (20, 80, 30), abs(math.sin(math.radians(angle))) * 0.4)
        d.ellipse([(ex - dri, ey - int(dri * 1.7)), (ex + dri, ey + int(dri * 0.6))], fill=shade)


# ── scene 1: abandoned ────────────────────────────────────────────────────────

def scene1_abandoned():
    img = Image.new("RGB", (W, H), (30, 25, 22))
    wall = (58, 52, 46)
    draw_room_shell(img, wall, (38, 33, 28), (48, 40, 32), (35, 28, 22))
    d = ImageDraw.Draw(img)

    for _ in range(18):
        x = rng.randint(50, W - 50)
        y0 = rng.randint(CEIL_Y, FLOOR_Y - 40)
        y1 = y0 + rng.randint(20, 80)
        d.line([(x, y0), (x + rng.randint(-8, 8), y1)], fill=(42, 36, 30), width=1)

    for _ in range(12):
        px = rng.randint(60, W - 60)
        py = rng.randint(VP[1] + 10, FLOOR_Y - 30)
        pw = rng.randint(15, 45)
        ph = rng.randint(8, 25)
        d.ellipse([(px - pw, py - ph), (px + pw, py + ph)], fill=(45, 38, 30))

    for wx in [160, 520, 880]:
        draw_window_perspective(img, wx, VP[1] - 80, 190, 220,
                                glass_col=(88, 78, 62), frame_col=(45, 35, 25))
        grime = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        gd = ImageDraw.Draw(grime)
        gd.rectangle([(wx, VP[1] - 80), (wx + 190, VP[1] + 140)], fill=(30, 25, 15, 90))
        img = Image.alpha_composite(img.convert("RGBA"), grime).convert("RGB")
        d = ImageDraw.Draw(img)

    draw_floor_planks(img, (48, 38, 28), (38, 30, 22))
    d = ImageDraw.Draw(img)

    d.polygon([(180, FLOOR_Y - 10), (340, FLOOR_Y - 30),
               (350, FLOOR_Y + 10), (190, FLOOR_Y + 25)], fill=(72, 50, 30))
    d.rectangle([(185, FLOOR_Y - 12), (200, FLOOR_Y + 40)], fill=(60, 42, 25))
    d.rectangle([(330, FLOOR_Y - 32), (345, FLOOR_Y + 20)], fill=(60, 42, 25))
    d.polygon([(760, FLOOR_Y - 35), (950, FLOOR_Y - 15),
               (945, FLOOR_Y + 5), (755, FLOOR_Y - 15)], fill=(68, 48, 28))

    for _ in range(14):
        bx = rng.randint(100, W - 100)
        by = rng.randint(FLOOR_Y + 5, H - 10)
        d.rectangle([(bx, by), (bx + rng.randint(20, 55), by + rng.randint(4, 12))],
                    fill=(55, 45, 32))

    haze = Image.new("RGBA", (W, H), (70, 60, 40, 70))
    img = Image.alpha_composite(img.convert("RGBA"), haze).convert("RGB")
    img = img.filter(ImageFilter.GaussianBlur(radius=1.2))
    img = add_noise(img, 14, seed=1)
    img = color_grade(img, tint=(-5, -5, 0), brightness=-0.5, contrast=1.1)
    img = vignette(img, 0.65)
    return add_caption(img, "Abandoned", "A forgotten classroom — still and silent")


# ── scene 2: clearing begins ──────────────────────────────────────────────────

def scene2_cleaning():
    img = Image.new("RGB", (W, H))
    wall = (82, 70, 55)
    draw_room_shell(img, wall, (55, 45, 35), (62, 50, 38), (48, 38, 28))

    for i, wx in enumerate([160, 520, 880]):
        gc = (105, 95, 72) if i == 0 else (165, 148, 110)
        draw_window_perspective(img, wx, VP[1] - 80, 190, 220,
                                glass_col=gc, frame_col=(55, 42, 28),
                                light_col=(220, 190, 130) if i > 0 else None)

    rays = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rd = ImageDraw.Draw(rays)
    for i in range(6):
        alpha = max(0, 38 - i * 6)
        offset = i * 18
        rd.polygon([(900 + offset, VP[1] - 60), (1050 + offset, VP[1] - 60),
                    (W, H), (W - 120 + offset, H)],
                   fill=(255, 210, 120, alpha))
    img = Image.alpha_composite(img.convert("RGBA"), rays).convert("RGB")

    draw_floor_planks(img, (65, 50, 35), (52, 40, 28))
    d = ImageDraw.Draw(img)

    d.polygon([(90, FLOOR_Y - 20), (270, FLOOR_Y - 38),
               (275, FLOOR_Y + 8), (95, FLOOR_Y + 22)], fill=(78, 55, 32))
    d.polygon([(95, FLOOR_Y + 8), (275, FLOOR_Y - 8),
               (280, FLOOR_Y + 35), (100, FLOOR_Y + 48)], fill=(68, 48, 28))

    bx = 880
    d.line([(bx, VP[1] + 30), (bx - 25, FLOOR_Y + 20)], fill=(165, 128, 72), width=7)
    d.polygon([(bx - 50, FLOOR_Y + 10), (bx + 5, FLOOR_Y),
               (bx - 15, FLOOR_Y + 40), (bx - 65, FLOOR_Y + 45)], fill=(185, 148, 88))

    for i in range(4):
        dust = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dd = ImageDraw.Draw(dust)
        cx2 = bx - 60 + i * 25
        cy2 = FLOOR_Y - 5 - i * 20
        r = 28 - i * 4
        dd.ellipse([(cx2 - r, cy2 - r // 2), (cx2 + r, cy2 + r // 2)],
                   fill=(175, 158, 118, 55 - i * 12))
        img = Image.alpha_composite(img.convert("RGBA"), dust).convert("RGB")
    d = ImageDraw.Draw(img)

    for _ in range(20):
        px = rng.randint(400, W - 50)
        py = rng.randint(VP[1], FLOOR_Y)
        r = rng.randint(1, 3)
        d.ellipse([(px - r, py - r), (px + r, py + r)], fill=(220, 195, 140))

    img = add_noise(img, 10, seed=2)
    img = color_grade(img, tint=(8, 2, -8), brightness=0.2, contrast=1.05)
    img = vignette(img, 0.55)
    return add_caption(img, "Clearing Begins", "Light finds its way back in")


# ── scene 3: renovation ───────────────────────────────────────────────────────

def scene3_renovation():
    img = Image.new("RGB", (W, H))
    wall = (232, 228, 218)
    draw_room_shell(img, wall, (215, 210, 200), (185, 155, 108), (155, 128, 88))

    for wx in [160, 520, 880]:
        draw_window_perspective(img, wx, VP[1] - 90, 190, 230,
                                glass_col=(240, 235, 210), frame_col=(105, 82, 52),
                                light_col=(255, 235, 180))

    draw_floor_planks(img, (185, 155, 108), (155, 125, 82))
    d = ImageDraw.Draw(img)

    sc = (145, 125, 98)
    d.rectangle([(0, int(H * 0.22)), (W, int(H * 0.22) + 6)], fill=sc)
    for sx in range(0, W, 220):
        d.rectangle([(sx, CEIL_Y), (sx + 7, FLOOR_Y)], fill=sc)
    d.rectangle([(0, int(H * 0.22) - 14), (W, int(H * 0.22))], fill=(170, 145, 105))

    px2 = 960
    d.rectangle([(px2, int(H * 0.22) + 10), (px2 + 8, FLOOR_Y - 40)], fill=(158, 128, 82))
    d.rectangle([(px2 - 20, FLOOR_Y - 80), (px2 + 38, FLOOR_Y - 40)], fill=(215, 215, 225))
    d.rectangle([(px2 - 20, FLOOR_Y - 82), (px2 + 38, FLOOR_Y - 75)], fill=(175, 175, 185))
    d.rectangle([(1080, FLOOR_Y - 60), (1145, FLOOR_Y - 5)], fill=(192, 195, 210))
    d.rectangle([(1078, FLOOR_Y - 65), (1147, FLOOR_Y - 58)], fill=(165, 168, 182))
    d.rectangle([(1090, FLOOR_Y - 5), (1098, FLOOR_Y + 12)], fill=(210, 212, 225))

    patch = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pd = ImageDraw.Draw(patch)
    pd.rectangle([(0, CEIL_Y), (250, FLOOR_Y)], fill=(245, 243, 238, 200))
    img = Image.alpha_composite(img.convert("RGBA"), patch).convert("RGB")

    img = add_noise(img, 7, seed=3)
    img = color_grade(img, tint=(0, 2, 5), brightness=1.5, contrast=0.98)
    img = vignette(img, 0.38)
    return add_caption(img, "Renovation Underway", "Fresh walls, new beginnings")


# ── scene 4: arranging ────────────────────────────────────────────────────────

def scene4_arranging():
    img = Image.new("RGB", (W, H))
    wall = (188, 205, 188)
    draw_room_shell(img, wall, (175, 190, 175), (195, 168, 122), (165, 140, 98))

    for wx in [120, 900]:
        draw_window_perspective(img, wx, VP[1] - 100, 210, 250,
                                glass_col=(245, 238, 210), frame_col=(108, 85, 52),
                                light_col=(240, 220, 170))

    draw_floor_planks(img, (195, 168, 122), (162, 135, 92))
    d = ImageDraw.Draw(img)

    for cx2, cy2, sc in [(220, FLOOR_Y + 55, 0.70), (420, FLOOR_Y + 80, 0.85),
                          (640, FLOOR_Y + 95, 1.00), (860, FLOOR_Y + 80, 0.85),
                          (1060, FLOOR_Y + 55, 0.70)]:
        draw_desk_perspective(d, cx2, cy2, scale=sc,
                              col=lerpC((175, 130, 72), (195, 152, 88), sc),
                              leg=(128, 95, 52))

    draw_plant_detailed(img, 55, H - 15, size=1.3, leaf_col=(55, 125, 62), pot_col=(128, 88, 55))

    warm = Image.new("RGBA", (W, H), (255, 245, 210, 22))
    img = Image.alpha_composite(img.convert("RGBA"), warm).convert("RGB")
    img = add_noise(img, 6, seed=4)
    img = color_grade(img, tint=(2, 5, -2), brightness=0.8, contrast=0.97)
    img = vignette(img, 0.40)
    return add_caption(img, "A Space Takes Shape", "Desks arranged for quiet reflection")


# ── scene 5: warmth ───────────────────────────────────────────────────────────

def scene5_warmth():
    img = Image.new("RGB", (W, H))
    wall = (228, 218, 198)
    draw_room_shell(img, wall, (215, 205, 185), (188, 158, 108), (158, 130, 88))

    for wx in [95, 890]:
        draw_window_perspective(img, wx, VP[1] - 105, 215, 260,
                                glass_col=(255, 235, 175), frame_col=(102, 80, 48),
                                light_col=(255, 220, 140))

    draw_floor_planks(img, (188, 158, 108), (155, 128, 85))
    d = ImageDraw.Draw(img)

    cushion_cols = [(178, 95, 75), (95, 148, 112), (178, 148, 72),
                    (112, 92, 158), (72, 122, 158)]
    for i in range(5):
        angle = math.radians(i * 72 - 90)
        cx2 = VP[0] + int(math.cos(angle) * 155)
        cy2 = int(FLOOR_Y + 88 + math.sin(angle) * 52)
        col = cushion_cols[i]
        d.ellipse([(cx2 - 42, cy2 - 22), (cx2 + 42, cy2 + 22)], fill=col)
        d.ellipse([(cx2 - 38, cy2 - 16), (cx2 + 38, cy2 + 12)],
                  fill=lerpC(col, (255, 255, 255), 0.2))

    shelf_y = FLOOR_Y - 15
    d.rectangle([(330, shelf_y - 72), (950, shelf_y)], fill=(138, 105, 62))
    d.rectangle([(330, shelf_y - 78), (950, shelf_y - 68)], fill=(158, 122, 75))
    book_cols = [(165, 72, 55), (55, 112, 158), (72, 142, 78),
                 (148, 122, 48), (108, 65, 142), (55, 128, 115), (175, 98, 62)]
    book_heights = [62, 55, 58, 66, 52, 60, 56]
    for bi, bc in enumerate(book_cols):
        bx2 = 348 + bi * 84
        bh2 = book_heights[bi]
        top_y = shelf_y - 72 - bh2
        d.rectangle([(bx2, top_y), (bx2 + 58, shelf_y - 72)], fill=bc)
        d.rectangle([(bx2, top_y), (bx2 + 58, top_y + 6)],
                    fill=lerpC(bc, (255, 255, 255), 0.3))

    draw_plant_detailed(img, 55, H - 10, size=1.45, leaf_col=(48, 118, 58))
    draw_plant_detailed(img, W - 55, H - 10, size=1.35, leaf_col=(52, 128, 62))
    draw_plant_detailed(img, 215, FLOOR_Y - 5, size=0.82, leaf_col=(58, 135, 65))
    draw_plant_detailed(img, W - 215, FLOOR_Y - 5, size=0.78, leaf_col=(55, 125, 60))

    d = ImageDraw.Draw(img)
    d.ellipse([(VP[0] - 12, CEIL_Y + 18), (VP[0] + 12, CEIL_Y + 44)], fill=(255, 238, 155))
    glow_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow_layer)
    gd.ellipse([(VP[0] - 65, CEIL_Y), (VP[0] + 65, CEIL_Y + 90)], fill=(255, 228, 120, 45))
    img = Image.alpha_composite(img.convert("RGBA"), glow_layer).convert("RGB")

    img = add_noise(img, 5, seed=5)
    img = color_grade(img, tint=(10, 5, -8), brightness=1.0, contrast=0.96)
    img = vignette(img, 0.42)
    return add_caption(img, "Warmth & Mindfulness", "Light, life, and quiet intention")


# ── scene 6: transformed ─────────────────────────────────────────────────────

def scene6_transformed():
    img = Image.new("RGB", (W, H))
    wall = (248, 244, 234)
    draw_room_shell(img, wall, (235, 230, 218), (195, 165, 118), (165, 138, 95))

    for wx in [75, 905]:
        draw_window_perspective(img, wx, VP[1] - 115, 225, 275,
                                glass_col=(255, 248, 205), frame_col=(98, 76, 46),
                                light_col=(255, 230, 148))

    draw_floor_planks(img, (195, 165, 118), (162, 135, 90))
    d = ImageDraw.Draw(img)

    for cx2, cy2, sc in [(285, FLOOR_Y + 65, 0.78), (640, FLOOR_Y + 92, 1.0),
                          (1000, FLOOR_Y + 65, 0.78)]:
        draw_desk_perspective(d, cx2, cy2, scale=sc,
                              col=lerpC((185, 142, 82), (205, 162, 98), sc))
        jw = int(55 * sc)
        jh = int(14 * sc)
        jy = cy2 - int(20 * sc)
        d.rectangle([(cx2 - jw, jy - jh), (cx2 + jw, jy)], fill=(248, 244, 234))
        d.line([(cx2, jy - jh), (cx2, jy)], fill=(195, 178, 148), width=2)
        for li in range(3):
            ly2 = jy - jh + int((li + 1) * jh / 4)
            d.line([(cx2 - jw + 4, ly2), (cx2 + jw - 4, ly2)], fill=(195, 185, 165), width=1)

    cand_x, cand_y = VP[0], FLOOR_Y + 30
    d.rectangle([(cand_x - 7, cand_y - 48), (cand_x + 7, cand_y)], fill=(242, 234, 208))
    d.polygon([(cand_x, cand_y - 60), (cand_x - 5, cand_y - 48),
               (cand_x + 5, cand_y - 48)], fill=(255, 212, 80))
    glow2 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    g2d = ImageDraw.Draw(glow2)
    for r2, a2 in [(80, 30), (55, 22), (35, 15)]:
        g2d.ellipse([(cand_x - r2, cand_y - 65 - r2 // 2),
                     (cand_x + r2, cand_y + r2 // 2)], fill=(255, 225, 100, a2))
    img = Image.alpha_composite(img.convert("RGBA"), glow2).convert("RGB")

    draw_plant_detailed(img, 50, H - 8, size=1.6, leaf_col=(45, 115, 55))
    draw_plant_detailed(img, W - 50, H - 8, size=1.5, leaf_col=(50, 122, 58))
    draw_plant_detailed(img, 200, FLOOR_Y - 2, size=0.95, leaf_col=(52, 128, 62))
    draw_plant_detailed(img, W - 200, FLOOR_Y - 2, size=0.90, leaf_col=(48, 118, 58))
    draw_plant_detailed(img, 420, FLOOR_Y - 2, size=0.68, leaf_col=(60, 135, 65))

    bloom = Image.new("RGBA", (W, H), (255, 248, 218, 28))
    img = Image.alpha_composite(img.convert("RGBA"), bloom).convert("RGB")
    img = img.filter(ImageFilter.GaussianBlur(radius=0.6))
    img = add_noise(img, 4, seed=6)
    img = color_grade(img, tint=(12, 8, -5), brightness=1.8, contrast=0.95)
    img = vignette(img, 0.38)
    return add_caption(img, "A Sanctuary for Self-Understanding", "Still.  Curious.  Whole.")


# ── crossfade & assemble ──────────────────────────────────────────────────────

def crossfade(a, b, frames):
    a_arr = np.array(a).astype(np.float32)
    b_arr = np.array(b).astype(np.float32)
    for i in range(frames):
        t = i / frames
        t = t * t * (3 - 2 * t)  # smoothstep ease
        yield np.clip(a_arr * (1 - t) + b_arr * t, 0, 255).astype(np.uint8)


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

    print(f"Assembling -> {OUT_PATH}")
    with iio.imopen(OUT_PATH, "w", plugin="pyav") as writer:
        writer.init_video_stream("libx264", fps=FPS)
        for idx, scene in enumerate(scenes):
            arr = np.array(scene)
            for _ in range(HOLD_F):
                writer.write_frame(arr)
            if idx < len(scenes) - 1:
                for frame in crossfade(scene, scenes[idx + 1], FADE_F):
                    writer.write_frame(frame)
        final = np.array(scenes[-1])
        for _ in range(HOLD_F):
            writer.write_frame(final)

    kb = os.path.getsize(OUT_PATH) // 1024
    print(f"Done — {OUT_PATH}  ({kb} KB)")


if __name__ == "__main__":
    main()
