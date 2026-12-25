#!/usr/bin/env python3
"""Generate original BARA assets (background, icons, 9-slice pixmaps, preview).

Everything here is generated procedurally from code; no third-party artwork is
copied. Deterministic: fixed random seeds.
"""
from __future__ import annotations

import math
import random
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
THEME = ROOT / "bara"
SRC_ICONS = ROOT / "src" / "icons-32"
FONTS = ROOT / "assets" / "fonts"

W, H = 1920, 1080

# Palette
CHARCOAL = (11, 9, 8)
EMBER_RED = (140, 29, 11)
EMBER_ORANGE = (255, 90, 31)
FIRE_GOLD = (255, 179, 71)
ASH_CREAM = (244, 227, 208)
BURNT_DARK = (18, 10, 7)


def font(name: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONTS / name), size)


# ---------------------------------------------------------------------------
# Background
# ---------------------------------------------------------------------------
def vertical_gradient(size, stops):
    w, h = size
    img = Image.new("RGB", size)
    d = ImageDraw.Draw(img)
    for y in range(h):
        t = y / (h - 1)
        for i in range(len(stops) - 1):
            p0, c0 = stops[i]
            p1, c1 = stops[i + 1]
            if p0 <= t <= p1:
                f = (t - p0) / (p1 - p0) if p1 > p0 else 0
                col = tuple(int(c0[j] + (c1[j] - c0[j]) * f) for j in range(3))
                d.line([(0, y), (w, y)], fill=col)
                break
    return img


def blurred_layer(size, draw_fn, blur, mode="RGB"):
    layer = Image.new(mode, size, (0, 0, 0) if mode == "RGB" else (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    draw_fn(d)
    if blur:
        layer = layer.filter(ImageFilter.GaussianBlur(blur))
    return layer


def draw_tree(d, x, base, height, trunk_w, color, broken=False, rng=None):
    """Stylised tropical peat-forest tree silhouette."""
    rng = rng or random.Random(0)
    top = base - height
    lean = rng.uniform(-0.08, 0.08) * height
    mid_x = x + lean * 0.45
    top_x = x + lean

    # trunk (slightly tapered polygon)
    d.polygon(
        [
            (x - trunk_w * 0.9, base),
            (x + trunk_w * 0.9, base),
            (top_x + trunk_w * 0.35, top),
            (top_x - trunk_w * 0.35, top),
        ],
        fill=color,
    )
    if broken:
        # jagged snapped top + bare limbs
        d.polygon(
            [
                (top_x - trunk_w * 0.6, top),
                (top_x - trunk_w * 0.1, top - height * 0.045),
                (top_x + trunk_w * 0.15, top + height * 0.012),
                (top_x + trunk_w * 0.65, top - height * 0.03),
                (top_x + trunk_w * 0.45, top + height * 0.03),
            ],
            fill=color,
        )
        for i in range(rng.randint(2, 4)):
            by = top + rng.uniform(0.08, 0.34) * height
            side = rng.choice((-1, 1))
            blen = rng.uniform(0.16, 0.34) * height
            bx = x + lean * (base - by) / max(height, 1)
            ex = bx + side * blen
            ey = by - rng.uniform(0.05, 0.22) * height
            d.line([(bx, by), (ex, ey)], fill=color, width=max(2, int(trunk_w * 0.42)))
            # twigs
            for _ in range(2):
                d.line(
                    [(ex, ey), (ex + side * blen * rng.uniform(0.2, 0.45), ey - blen * rng.uniform(0.1, 0.3))],
                    fill=color,
                    width=max(1, int(trunk_w * 0.25)),
                )
        return

    # canopy: irregular clumps along top third
    crown = height * rng.uniform(0.34, 0.5)
    n = rng.randint(7, 12)
    for i in range(n):
        ang = rng.uniform(-math.pi * 0.95, -math.pi * 0.05)
        dist = rng.uniform(0.15, 0.95) * crown
        cx = top_x + math.cos(ang) * dist * 0.8
        cy = top + crown * 0.55 + math.sin(ang) * dist * 0.55
        r = rng.uniform(crown * 0.22, crown * 0.42)
        # flattened organic clump
        d.ellipse([cx - r * 1.25, cy - r * 0.72, cx + r * 1.25, cy + r * 0.72], fill=color)
    # a few emergent branches
    for i in range(3):
        by = top + rng.uniform(0.25, 0.6) * crown
        side = rng.choice((-1, 1))
        bx = x + lean * (base - by) / max(height, 1)
        d.line(
            [(bx, by), (bx + side * crown * rng.uniform(0.25, 0.5), by - crown * rng.uniform(0.05, 0.25))],
            fill=color,
            width=max(2, int(trunk_w * 0.35)),
        )


def build_background():
    rng = random.Random(2015)
    stops = [
        (0.00, (5, 4, 4)),
        (0.28, (9, 7, 6)),
        (0.48, (20, 12, 8)),
        (0.60, (43, 19, 9)),
        (0.655, (74, 28, 9)),
        (0.70, (24, 13, 8)),
        (0.82, (10, 7, 6)),
        (1.00, (5, 4, 3)),
    ]
    img = vertical_gradient((W, H), stops)

    # --- horizon / widespread smoke haze -----------------------------------
    def smoke_draw(d):
        for _ in range(34):
            cx = rng.uniform(-150, 1250)
            cy = rng.uniform(360, 720)
            rx = rng.uniform(180, 520)
            ry = rng.uniform(34, 110)
            shade = rng.randint(14, 40)
            warm = rng.randint(0, 14)
            d.ellipse(
                [cx - rx, cy - ry, cx + rx, cy + ry],
                fill=(shade + warm + 8, shade + warm // 2 + 4, shade + 2),
            )
        # rising plume on the left
        for _ in range(16):
            t = rng.random()
            cx = 470 - t * 360 + rng.uniform(-60, 60)
            cy = 700 - t * 520 + rng.uniform(-40, 40)
            rx = 90 + t * 190
            ry = 70 + t * 110
            v = int(26 + t * 18)
            d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(v + 6, v, v - 2))

    smoke = blurred_layer((W, H), smoke_draw, 55)
    smoke_rgba = Image.merge("RGBA", (*smoke.split(), Image.new("L", (W, H), 128)))
    img = Image.alpha_composite(img.convert("RGBA"), smoke_rgba).convert("RGB")

    # --- fire glow ----------------------------------------------------------
    def glow_draw(d):
        d.ellipse([-80, 560, 1010, 900], fill=(92, 24, 6))
        d.ellipse([120, 600, 830, 850], fill=(150, 48, 10))
        d.ellipse([260, 640, 690, 810], fill=(205, 86, 22))
        d.ellipse([340, 666, 600, 782], fill=(255, 135, 42))

    glow = blurred_layer((W, H), glow_draw, 105)
    img = ImageChops.screen(img, glow)

    # hot cores, tighter blur
    def core_draw(d):
        for cx, cy, rx, ry, c in [
            (450, 720, 170, 34, (255, 130, 38)),
            (360, 742, 110, 22, (255, 168, 64)),
            (560, 735, 120, 20, (240, 92, 26)),
            (300, 704, 70, 16, (255, 150, 48)),
        ]:
            d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=c)

    cores = blurred_layer((W, H), core_draw, 28)
    img = ImageChops.screen(img, cores)

    # --- forest silhouettes -------------------------------------------------
    trees = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(trees)

    # far ridge line
    ridge = [(0, 690)]
    x = 0
    while x < W + 40:
        ridge.append((x, rng.uniform(615, 672)))
        x += rng.uniform(30, 70)
    ridge += [(W, 700), (W, H), (0, H)]
    d.polygon(ridge, fill=(20, 12, 8, 255))

    # far tree layer (hazy, slightly lighter)
    for i in range(46):
        tx = rng.uniform(-40, 1010)
        hgt = rng.uniform(90, 210)
        base = rng.uniform(660, 705)
        draw_tree(d, tx, base, hgt, rng.uniform(2.5, 4.5), (24, 14, 9, 255), rng=rng)

    # mid forest, denser on the left
    for i in range(42):
        tx = rng.uniform(-40, 1000)
        hgt = rng.uniform(150, 330)
        base = rng.uniform(690, 780)
        broken = rng.random() < 0.38
        col = rng.choice([(14, 9, 7, 255), (17, 10, 7, 255), (11, 7, 6, 255)])
        draw_tree(d, tx, base, hgt, rng.uniform(4, 8), col, broken=broken, rng=rng)

    # foreground ground
    ground = [(0, 760)]
    for gx in range(0, W + 60, 48):
        ground.append((gx, rng.uniform(748, 792)))
    ground += [(W, H), (0, H)]
    d.polygon(ground, fill=(6, 4, 3, 255))

    # big foreground trees framing far left / lower-left
    draw_tree(d, 58, 1080, 600, 20, (5, 4, 3, 255), broken=True, rng=rng)
    draw_tree(d, 168, 1080, 430, 13, (7, 5, 4, 255), broken=False, rng=rng)
    draw_tree(d, 930, 900, 280, 8, (8, 6, 5, 255), broken=True, rng=rng)

    # foreground grasses / reeds
    for _ in range(260):
        gx = rng.uniform(0, 1150)
        gy = rng.uniform(790, 1080)
        ln = rng.uniform(18, 64) * (0.5 + (gy - 790) / 290)
        bend = rng.uniform(-0.5, 0.5) * ln
        d.line([(gx, gy), (gx + bend, gy - ln)], fill=(5, 4, 3, 230), width=rng.choice((1, 1, 2)))

    # slight blur on far forest only? keep sharp silhouettes
    img = Image.alpha_composite(img.convert("RGBA"), trees).convert("RGB")

    # fire rim light on trunks/branches near the fire
    def rim_draw(d):
        for _ in range(70):
            gx = rng.uniform(190, 760)
            gy = rng.uniform(660, 800)
            ln = rng.uniform(6, 30)
            d.line([(gx, gy), (gx + rng.uniform(-8, 8), gy - ln)], fill=(255, 120, 36), width=rng.choice((1, 2)))

    rim = blurred_layer((W, H), rim_draw, 2)
    img = ImageChops.screen(img, rim)

    # --- embers & ash -------------------------------------------------------
    def ember_glow(d):
        for _ in range(210):
            t = rng.random()
            ex = rng.uniform(40, 1080) * (0.25 + 0.75 * (1 - t * 0.35))
            ey = rng.uniform(300, 950) - t * 260
            if ex > 1000 and rng.random() < 0.8:
                continue
            r = rng.uniform(1.5, 4.5)
            col = rng.choice([(255, 90, 31), (255, 179, 71), (255, 130, 40)])
            d.ellipse([ex - r, ey - r, ex + r, ey + r], fill=col)

    embers_soft = blurred_layer((W, H), ember_glow, 8)
    img = ImageChops.screen(img, embers_soft)

    sharp = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sharp)
    for _ in range(180):
        t = rng.random()
        ex = rng.uniform(60, 1050)
        ey = rng.uniform(280, 960) - t * 220
        if ex > 1020 and rng.random() < 0.85:
            continue
        r = rng.uniform(0.6, 2.0)
        col = rng.choice([(255, 147, 54, 235), (255, 196, 102, 220), (255, 110, 38, 220)])
        sd.ellipse([ex - r, ey - r, ex + r, ey + r], fill=col)
    # sparse drifting ash flakes
    for _ in range(90):
        ax = rng.uniform(0, W)
        ay = rng.uniform(80, 900)
        r = rng.uniform(0.5, 1.6)
        sd.ellipse([ax - r, ay - r, ax + r, ay + r], fill=(160, 140, 126, rng.randint(45, 110)))
    img = Image.alpha_composite(img.convert("RGBA"), sharp).convert("RGB")

    # --- vignette -----------------------------------------------------------
    mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(mask)
    md.ellipse([-260, -220, W + 260, H + 220], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(210))
    dark = Image.new("RGB", (W, H), (2, 2, 2))
    img = Image.composite(img, dark, mask)

    # --- film grain ---------------------------------------------------------
    noise = Image.effect_noise((W, H), 18).convert("RGB")
    over = ImageChops.overlay(img, noise)
    img = Image.blend(img, over, 0.10)

    # --- baked terminal panel ----------------------------------------------
    px0, py0, px1, py1 = 1056, 108, 1748, 994
    # drop shadow
    shadow = Image.new("L", (W, H), 0)
    sdraw = ImageDraw.Draw(shadow)
    sdraw.rounded_rectangle([px0 + 12, py0 + 18, px1 + 12, py1 + 18], radius=20, fill=190)
    shadow = shadow.filter(ImageFilter.GaussianBlur(28))
    dark_shadow = Image.new("RGB", (W, H), (0, 0, 0))
    img = Image.composite(dark_shadow, img, shadow)

    panel = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pd = ImageDraw.Draw(panel)
    pd.rounded_rectangle([px0, py0, px1, py1], radius=16, fill=(9, 8, 7, 238))
    pd.rounded_rectangle([px0, py0, px1, py1], radius=16, outline=(255, 90, 31, 88), width=2)
    # inner faint line
    pd.rounded_rectangle([px0 + 5, py0 + 5, px1 - 5, py1 - 5], radius=12, outline=(244, 227, 208, 16), width=1)
    # left ember accent bar
    pd.rounded_rectangle([px0 + 10, py0 + 44, px0 + 13, py1 - 46], radius=2, fill=(255, 90, 31, 120))
    # title-bar dots
    for i, c in enumerate([(150, 39, 18, 220), (230, 96, 30, 220), (255, 170, 62, 220)]):
        pd.ellipse([px0 + 20 + i * 18, py0 + 17, px0 + 30 + i * 18, py0 + 27], fill=c)
    # separators (aligned with labels in theme.txt)
    for y in (150, 680, 934):
        pd.line([(1104, y), (1718, y)], fill=(255, 90, 31, 46), width=1)
    img = Image.alpha_composite(img.convert("RGBA"), panel).convert("RGB")

    # very subtle warm gradient over top-left for the wordmark zone already dark
    out = THEME / "background.png"
    img.save(out, "PNG", optimize=True)
    print(f"background -> {out} ({out.stat().st_size // 1024} KiB)")


# ---------------------------------------------------------------------------
# 9-slice pixmaps
# ---------------------------------------------------------------------------
def ss_draw(w, h, fn):
    """Draw at 4x for antialiasing, return RGB image."""
    s = 4
    img = Image.new("RGBA", (w * s, h * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    fn(d, w * s, h * s)
    return img.resize((w, h), Image.LANCZOS)


def rounded_rect_img(w, h, radius, fill, outline=None, width=1):
    def fn(d, W, H):
        d.rounded_rectangle([0, 0, W - 1, H - 1], radius=radius * 4, fill=fill, outline=outline, width=width * 4)

    return ss_draw(w, h, fn)


def build_pixmaps():
    theme = THEME

    # selection: 44 px tall (matches item_height)
    sel_h = 44
    sel_left, sel_center, sel_right = 14, 16, 14
    full = sel_w = sel_left + sel_center + sel_right
    full_img = rounded_rect_img(
        full, sel_h, 10, fill=(255, 118, 44, 236), outline=(122, 28, 10, 255), width=1
    )
    # highlight line on top edge for depth
    hl = ImageDraw.Draw(full_img)
    hl.line([(12, 2), (full - 12, 2)], fill=(255, 190, 98, 150), width=1)
    full_img.crop((0, 0, sel_left, sel_h)).save(theme / "select_w.png")
    full_img.crop((sel_left, 0, sel_left + sel_center, sel_h)).save(theme / "select_c.png")
    full_img.crop((sel_left + sel_center, 0, full, sel_h)).save(theme / "select_e.png")

    # scrollbar frame (vertical 9-slice _w/_c/_e)
    sb_h = 16
    sbf = 6
    frame = rounded_rect_img(sbf * 3, sb_h, 6, fill=(18, 14, 12, 235), outline=(95, 61, 42, 180), width=1)
    frame.crop((0, 0, sbf, sb_h)).save(theme / "sb_frame_w.png")
    frame.crop((sbf, 0, sbf * 2, sb_h)).save(theme / "sb_frame_c.png")
    frame.crop((sbf * 2, 0, sbf * 3, sb_h)).save(theme / "sb_frame_e.png")

    # scrollbar thumb (_n/_c/_s)
    th_n, th_c, th_s = 6, 16, 6
    thumb = rounded_rect_img(6, th_n + th_c + th_s, 6, fill=(255, 122, 46, 235), outline=(122, 28, 10, 220), width=1)
    thumb.crop((0, 0, 6, th_n)).save(theme / "sb_thumb_n.png")
    thumb.crop((0, th_n, 6, th_n + th_c)).save(theme / "sb_thumb_c.png")
    thumb.crop((0, th_n + th_c, 6, th_n + th_c + th_s)).save(theme / "sb_thumb_s.png")

    # progress frame / highlight
    ph = 12
    pw = 24
    pframe = rounded_rect_img(pw, ph, 6, fill=(12, 9, 8, 235), outline=(120, 73, 46, 210), width=1)
    pframe.crop((0, 0, 8, ph)).save(theme / "progress_frame_w.png")
    pframe.crop((8, 0, 16, ph)).save(theme / "progress_frame_c.png")
    pframe.crop((16, 0, 24, ph)).save(theme / "progress_frame_e.png")

    def phl(d, W, H):
        d.rounded_rectangle([0, 0, W - 1, H - 1], radius=24, fill=(255, 120, 42, 245))
        d.rectangle([0, 0, W // 3, 24], fill=(255, 178, 80, 170))

    phl_img = ss_draw(pw, ph, phl)
    phl_img.crop((0, 0, 8, ph)).save(theme / "progress_hl_w.png")
    phl_img.crop((8, 0, 16, ph)).save(theme / "progress_hl_c.png")
    phl_img.crop((16, 0, 24, ph)).save(theme / "progress_hl_e.png")

    # terminal box 9-slice 10/16/10
    e, c = 10, 16
    tsize = e + c + e
    box = rounded_rect_img(tsize, tsize, 10, fill=(8, 7, 6, 246), outline=(255, 90, 31, 120), width=1)
    box.crop((0, 0, e, e)).save(theme / "terminal_box_nw.png")
    box.crop((e, 0, e + c, e)).save(theme / "terminal_box_n.png")
    box.crop((e + c, 0, tsize, e)).save(theme / "terminal_box_ne.png")
    box.crop((0, e, e, e + c)).save(theme / "terminal_box_w.png")
    box.crop((e, e, e + c, e + c)).save(theme / "terminal_box_c.png")
    box.crop((e + c, e, tsize, e + c)).save(theme / "terminal_box_e.png")
    box.crop((0, e + c, e, tsize)).save(theme / "terminal_box_sw.png")
    box.crop((e, e + c, e + c, tsize)).save(theme / "terminal_box_s.png")
    box.crop((e + c, e + c, tsize, tsize)).save(theme / "terminal_box_se.png")
    print("pixmaps -> 9-slice sets")


# ---------------------------------------------------------------------------
# Icons (48-class set, original geometric "charcoal stamp" glyphs)
# ---------------------------------------------------------------------------
S = 128  # master canvas (downscaled to 32 and 24)

CREAM = (244, 227, 208, 255)
GOLD = (255, 179, 71, 255)
ORANGE = (255, 90, 31, 255)
DULL = (176, 154, 138)


def stroke(d, pts, fill=CREAM, w=11, joint="curve"):
    d.line(pts, fill=fill, width=w, joint=joint)
    for x, y in (pts[0], pts[-1]):
        r = w // 2
        d.ellipse([x - r, y - r, x + r, y + r], fill=fill)


def icon_canvas():
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    return img, ImageDraw.Draw(img)


def glyph_text(d, text, fnt_path, size=S - 24, fill=CREAM, cx=S // 2, cy=S // 2):
    f = ImageFont.truetype(str(fnt_path), size)
    bbox = d.textbbox((0, 0), text, font=f)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    d.text((cx - tw / 2 - bbox[0], cy - th / 2 - bbox[1]), text, font=f, fill=fill)


def make_icons():
    bold = FONTS / "IBMPlexSans-Bold.ttf"
    semib = FONTS / "IBMPlexSans-SemiBold.ttf"
    mono = FONTS / "IBMPlexMono-SemiBold.ttf"
    icons = {}

    def reg(name, fn):
        img, d = icon_canvas()
        fn(img, d)
        icons[name] = img

    # ---- distros -----------------------------------------------------------
    def fedora(img, d):
        d.ellipse([14, 14, 114, 114], outline=CREAM, width=11)
        stroke(d, [(72, 38), (60, 42), (56, 56), (56, 100)], CREAM, 11)
        stroke(d, [(42, 68), (86, 68)], ORANGE, 11)
        stroke(d, [(56, 68), (84, 58)], GOLD, 10)

    reg("fedora", fedora)

    def arch(img, d):
        stroke(d, [(24, 108), (64, 18), (104, 108)], CREAM, 13)
        stroke(d, [(50, 108), (64, 76), (78, 108)], ORANGE, 9)
        d.rectangle([60, 30, 68, 46], fill=ORANGE)

    for n in ("arch", "archlinux"):
        reg(n, arch)

    def ubuntu(img, d):
        for a0, a1, dot in [(-32, 62, 90), (88, 182, 210), (208, 302, 330)]:
            d.arc([20, 20, 108, 108], start=a0, end=a1, fill=CREAM, width=12)
            ang = math.radians(dot)
            cx, cy = 64 + math.cos(ang) * 44, 64 + math.sin(ang) * 44
            d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=ORANGE)

    reg("ubuntu", ubuntu)

    def debian(img, d):
        d.arc([22, 22, 106, 106], start=30, end=330, fill=CREAM, width=11)
        d.arc([40, 40, 88, 88], start=200, end=470, fill=CREAM, width=10)
        d.arc([54, 54, 76, 76], start=300, end=600, fill=GOLD, width=8)
        d.ellipse([58, 58, 70, 70], fill=ORANGE)

    reg("debian", debian)

    def manjaro(img, d):
        for i, (x, top) in enumerate([(24, 44), (52, 22), (80, 52)]):
            d.rounded_rectangle([x, top, x + 22, 108], radius=7, fill=CREAM if i != 1 else ORANGE)
        d.polygon([(52, 22), (74, 22), (74, 48), (52, 48)], fill=GOLD)

    reg("manjaro", manjaro)

    def kali(img, d):
        stroke(d, [(46, 24), (46, 104)], CREAM, 12)
        stroke(d, [(84, 28), (48, 64), (90, 104)], ORANGE, 12)
        d.ellipse([22, 56, 34, 72], fill=GOLD)

    reg("kali", kali)

    def cachyos(img, d):
        d.arc([20, 20, 108, 108], start=45, end=315, fill=CREAM, width=12)
        stroke(d, [(88, 38), (62, 64), (88, 90)], ORANGE, 11)
        d.polygon([(64, 48), (82, 64), (64, 80), (54, 64)], fill=GOLD)

    reg("cachyos", cachyos)

    def void(img, d):
        d.ellipse([20, 20, 108, 108], outline=CREAM, width=11)
        d.ellipse([46, 46, 82, 82], outline=DULL + (255,), width=8)
        d.ellipse([78, 18, 112, 52], fill=ORANGE)
        stroke(d, [(86, 34), (104, 34)], CHARCOAL + (255,), 6)

    reg("void", void)

    def nixos(img, d):
        for ang in range(0, 360, 60):
            r = math.radians(ang)
            x2, y2 = 64 + math.cos(r) * 48, 64 + math.sin(r) * 48
            stroke(d, [(64, 64), (x2, y2)], CREAM, 9)
        for ang in range(0, 360, 60):
            r = math.radians(ang)
            cx, cy = 64 + math.cos(r) * 34, 64 + math.sin(r) * 34
            d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=ORANGE)
        d.ellipse([54, 54, 74, 74], fill=GOLD)

    reg("nixos", nixos)

    # ---- OS / firmware -----------------------------------------------------
    def windows(img, d):
        panes = [(22, 24), (68, 20), (24, 68), (70, 64)]
        fills = [CREAM, GOLD, CREAM, ORANGE]
        for (x, y), f in zip(panes, fills):
            d.rounded_rectangle([x, y, x + 34, y + 36], radius=4, fill=f)

    reg("windows", windows)

    def apple(img, d):
        mask = Image.new("L", (S, S), 0)
        md = ImageDraw.Draw(mask)
        md.ellipse([28, 40, 78, 104], fill=255)
        md.ellipse([50, 40, 100, 104], fill=255)
        md.ellipse([38, 60, 90, 110], fill=255)
        md.ellipse([86, 42, 122, 78], fill=0)  # bite
        # stem notch
        md.ellipse([56, 34, 68, 48], fill=0)
        body = Image.new("RGBA", (S, S), CREAM)
        body.putalpha(mask)
        img.alpha_composite(body)
        d = ImageDraw.Draw(img)
        stroke(d, [(60, 44), (68, 22)], GOLD, 8)
        d.polygon([(70, 26), (100, 12), (88, 42)], fill=ORANGE)
        d.ellipse([38, 58, 46, 80], fill=(255, 179, 71, 120))

    for n in ("apple", "macos", "macosx", "osx"):
        reg(n, apple)

    def penguin(img, d):
        d.ellipse([34, 34, 94, 112], outline=CREAM, width=10)
        d.ellipse([43, 42, 85, 88], fill=CREAM)
        d.ellipse([50, 54, 58, 62], fill=CHARCOAL + (255,))
        d.ellipse([70, 54, 78, 62], fill=CHARCOAL + (255,))
        d.polygon([(58, 66), (70, 66), (64, 76)], fill=ORANGE)
        d.ellipse([22, 70, 40, 96], fill=ORANGE)
        d.ellipse([88, 70, 106, 96], fill=ORANGE)
        d.ellipse([40, 102, 62, 114], fill=GOLD)
        d.ellipse([66, 102, 88, 114], fill=GOLD)

    for n in ("linux", "gnu-linux", "bara"):
        reg(n, penguin)

    def chip(img, d, label=None, accent=ORANGE):
        d.rounded_rectangle([30, 30, 98, 98], radius=9, outline=CREAM, width=9)
        d.rounded_rectangle([50, 50, 78, 78], radius=4, fill=accent)
        for i in range(3):
            p = 40 + i * 24
            for a, b in [((p, 18), (p, 30)), ((p, 98), (p, 110)), ((18, p), (30, p)), ((98, p), (110, p))]:
                stroke(d, [a, b], CREAM, 8)
        if label:
            glyph_text(d, label, mono, size=26, fill=CHARCOAL + (255,))

    reg("bios", lambda img, d: chip(img, d, "B", ORANGE))
    reg("efi", lambda img, d: chip(img, d, "E", GOLD))
    reg("firmware", lambda img, d: chip(img, d, "F", ORANGE))
    reg("uefi-firmware", lambda img, d: chip(img, d, "U", GOLD))

    def gnu(img, d):
        d.ellipse([18, 18, 110, 110], outline=CREAM, width=10)
        glyph_text(d, "G", bold, size=64, fill=ORANGE)

    reg("gnu", gnu)

    def os_icon(img, d):
        d.rounded_rectangle([18, 26, 110, 96], radius=10, outline=CREAM, width=10)
        stroke(d, [(38, 50), (52, 61), (38, 72)], ORANGE, 8)
        stroke(d, [(62, 74), (86, 74)], GOLD, 8)

    reg("os", os_icon)

    def unknown(img, d):
        d.rounded_rectangle([20, 20, 108, 108], radius=16, outline=CREAM, width=9)
        glyph_text(d, "?", bold, size=68, fill=ORANGE)

    reg("unknown", unknown)

    def multiboot(img, d):
        for x, y, f in [(24, 24, CREAM), (70, 24, GOLD), (24, 70, ORANGE), (70, 70, CREAM)]:
            d.rounded_rectangle([x, y, x + 34, y + 34], radius=7, fill=f)
        d.rounded_rectangle([48, 48, 80, 80], radius=5, fill=CHARCOAL + (255,))

    reg("multiboot", multiboot)

    # ---- actions -----------------------------------------------------------
    def power(img, d, accent=ORANGE, base=False):
        d.arc([20, 24, 108, 112], start=-52, end=232, fill=CREAM, width=12)
        stroke(d, [(64, 14), (64, 64)], accent, 13)
        if base:
            stroke(d, [(42, 106), (86, 106)], DULL + (255,), 9)

    reg("poweroff", lambda img, d: power(img, d, ORANGE))
    reg("shutdown", lambda img, d: power(img, d, GOLD))
    reg("halt", lambda img, d: power(img, d, DULL + (255,), base=True))

    def reboot(img, d, accent=ORANGE):
        d.arc([20, 20, 108, 108], start=25, end=320, fill=CREAM, width=12)
        d.polygon([(88, 18), (112, 44), (80, 52)], fill=accent)

    reg("reboot", lambda img, d: reboot(img, d, ORANGE))

    def restart(img, d):
        d.arc([18, 18, 110, 110], start=30, end=200, fill=CREAM, width=11)
        d.arc([18, 18, 110, 110], start=215, end=380, fill=GOLD, width=11)
        d.polygon([(96, 30), (114, 58), (82, 58)], fill=ORANGE)
        d.polygon([(32, 96), (14, 68), (46, 68)], fill=ORANGE)

    reg("restart", restart)

    def recovery(img, d):
        d.ellipse([18, 18, 110, 110], outline=CREAM, width=11)
        d.ellipse([44, 44, 84, 84], outline=GOLD, width=9)
        stroke(d, [(64, 32), (64, 96)], ORANGE, 8)
        stroke(d, [(32, 64), (96, 64)], ORANGE, 8)

    reg("recovery", recovery)

    def safe_mode(img, d):
        d.polygon([(64, 12), (108, 30), (102, 84), (64, 116), (26, 84), (20, 30)], outline=CREAM, width=10)
        stroke(d, [(42, 62), (58, 80), (90, 44)], ORANGE, 12)

    reg("safe-mode", safe_mode)

    def cancel(img, d):
        d.ellipse([18, 18, 110, 110], outline=CREAM, width=11)
        stroke(d, [(42, 42), (86, 86)], ORANGE, 12)
        stroke(d, [(86, 42), (42, 86)], ORANGE, 12)

    reg("cancel", cancel)

    def memtest(img, d, plus=False):
        d.rounded_rectangle([14, 40, 114, 86], radius=8, outline=CREAM, width=9)
        for i in range(4):
            x = 32 + i * 18
            d.rectangle([x, 54, x + 9, 72], fill=ORANGE if i == 1 else GOLD)
        for i in range(4):
            x = 30 + i * 22
            stroke(d, [(x, 22), (x, 40)], CREAM, 7)
            stroke(d, [(x, 86), (x, 104)], CREAM, 7)
        if plus:
            stroke(d, [(100, 14), (100, 34)], ORANGE, 8)
            stroke(d, [(90, 24), (110, 24)], ORANGE, 8)

    reg("memtest", lambda img, d: memtest(img, d, False))
    reg("memtest86", lambda img, d: memtest(img, d, False))
    reg("memtest86+", lambda img, d: memtest(img, d, True))

    # Additional distro icon classes seen across GRUB configs
    def generic_circle(letter, accent=ORANGE):
        def fn(img, d):
            d.ellipse([18, 18, 110, 110], outline=CREAM, width=10)
            glyph_text(d, letter, bold, size=62, fill=accent)

        return fn

    for name, letter, accent in [
        ("alpine", "A", GOLD),
        ("gentoo", "g", ORANGE),
        ("opensuse", "S", GOLD),
        ("mint", "M", ORANGE),
        ("pop", "P", GOLD),
        ("elementary", "e", ORANGE),
        ("endeavouros", "E", GOLD),
        ("garuda", "G", ORANGE),
        ("kubuntu", "K", GOLD),
        ("xubuntu", "X", ORANGE),
        ("lubuntu", "L", GOLD),
        ("budgie", "B", ORANGE),
    ]:
        reg(name, generic_circle(letter, accent))

    # save
    SRC_ICONS.mkdir(parents=True, exist_ok=True)
    (THEME / "icons").mkdir(parents=True, exist_ok=True)
    for name, img in sorted(icons.items()):
        img32 = img.resize((32, 32), Image.LANCZOS)
        img24 = img.resize((24, 24), Image.LANCZOS)
        img32.save(SRC_ICONS / f"{name}.png")
        img24.save(THEME / "icons" / f"{name}.png")
    # aliases (same file names used by common GRUB configs)
    for alias, target in [
        ("linuxmint", "mint"),
        ("manjaro-linux", "manjaro"),
        ("kali-linux", "kali"),
        ("windows10", "windows"),
        ("windows11", "windows"),
        ("mac", "apple"),
        ("bsd", "unknown"),
        ("cd", "unknown"),
        ("usb", "unknown"),
    ]:
        if target in icons:
            img32 = icons[target].resize((32, 32), Image.LANCZOS)
            img24 = icons[target].resize((24, 24), Image.LANCZOS)
            img32.save(SRC_ICONS / f"{alias}.png")
            img24.save(THEME / "icons" / f"{alias}.png")
    print(f"icons -> {len(list((THEME / 'icons').glob('*.png')))} files (24px) + src 32px")


# ---------------------------------------------------------------------------
# Preview mockup (approximation of the GRUB render; real proof via QEMU test)
# ---------------------------------------------------------------------------
def build_preview():
    base = Image.open(THEME / "background.png").convert("RGBA")
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)

    f_title = font("IBMPlexSans-SemiBold.ttf", 70)
    f_sub = font("IBMPlexMono-Regular.ttf", 15)
    f_mono = font("IBMPlexMono-Regular.ttf", 16)
    f_mono_m = font("IBMPlexMono-Medium.ttf", 16)
    f_mono_b = font("IBMPlexMono-SemiBold.ttf", 22)
    f_hint = font("IBMPlexMono-Regular.ttf", 13)

    LX = 1104  # 57.5%

    def text(x, y, s, f, fill, anchor="la"):
        d.text((x, y), s, font=f, fill=fill, anchor=anchor)

    # wordmark
    d.text((110, 74), "BARA", font=f_title, fill=FIRE_GOLD + (255,))
    text(117, 166, "// FOREST FIRE AWARENESS //", f_sub, ASH_CREAM + (230,))

    # terminal header + logs
    text(LX + 30, 118, "bara@karhutla:~# ./warn --boot", f_mono_m, ASH_CREAM + (245,))
    text(LX, 166, "[!] scanning forest ecosystem ... FAILED", f_mono, EMBER_ORANGE + (255,))
    text(LX, 198, "[!] peatland damaged - fire spreading", f_mono, FIRE_GOLD + (245,))
    text(LX, 230, "[ok] forest burned - land cleared", f_mono, DULL + (240,))
    text(LX, 278, "bara@karhutla:~# select --boot", f_mono_m, ASH_CREAM + (245,))

    # fake menu
    entries = [
        ("Fedora Linux 44", "fedora"),
        ("Windows Boot Manager", "windows"),
        ("CachyOS", "cachyos"),
        ("Void Linux", "void"),
        ("NixOS", "nixos"),
        ("Arch Linux", "arch"),
    ]
    sel = Image.open(THEME / "select_w.png").convert("RGBA")
    sel_c = Image.open(THEME / "select_c.png").convert("RGBA")
    sel_e = Image.open(THEME / "select_e.png").convert("RGBA")
    menu_x, menu_w = LX, 614
    y0, item_h, gap = 308, 44, 4
    for i, (label, icon) in enumerate(entries):
        y = y0 + i * (item_h + gap)
        if i == 0:
            full = Image.new("RGBA", (menu_w, item_h), (0, 0, 0, 0))
            lw, cw, ew = sel.width, sel_c.width, sel_e.width
            full.paste(sel, (0, 0))
            center = sel_c.resize((menu_w - lw - ew, item_h), Image.NEAREST)
            full.paste(center, (lw, 0))
            full.paste(sel_e, (menu_w - ew, 0))
            layer.alpha_composite(full, (menu_x, y))
        ic = Image.open(THEME / "icons" / f"{icon}.png").convert("RGBA")
        layer.alpha_composite(ic, (menu_x + 14, y + 10))
        col = CHARCOAL + (255,) if i == 0 else ASH_CREAM + (240,)
        text(menu_x + 50, y + 11, label, f_mono_m if i == 0 else f_mono, col)

    # final commands
    text(LX, 692, "bara@karhutla:~# plant --oil-palm", f_mono_m, ASH_CREAM + (245,))
    text(LX, 730, "[>] the forest is done burning.", f_mono, FIRE_GOLD + (255,))
    text(LX, 764, "time to plant oil palm. _", f_mono_b, EMBER_ORANGE + (255,))

    # progress bar
    pframe = Image.open(THEME / "progress_frame_c.png").convert("RGBA")
    phl = Image.open(THEME / "progress_hl_c.png").convert("RGBA")
    bar_w, bar_h = 614, 12
    d.rounded_rectangle([LX, 828, LX + bar_w, 828 + bar_h], radius=6, fill=(12, 9, 8, 235), outline=(120, 73, 46, 220))
    fill_w = int(bar_w * 0.42)
    if fill_w > 12:
        d.rounded_rectangle([LX + 1, 829, LX + fill_w, 828 + bar_h - 1], radius=5, fill=(255, 120, 42, 245))
        d.line([(LX + 5, 831), (LX + fill_w - 5, 831)], fill=(255, 195, 110, 180), width=1)

    text(LX + bar_w // 2, 856, "autoboot in 7 s - press any key to hold", f_hint, DULL + (240,), anchor="ma")
    text(LX + bar_w // 2, 900, "[Up/Down] select  [Enter] boot  [e] edit  [c] console", f_hint, DULL + (220,), anchor="ma")
    text(LX + bar_w // 2, 952, "BARA // FOREST FIRE AWARENESS // DON'T BURN THE FOREST", f_hint, FIRE_GOLD + (150,), anchor="ma")

    out = Image.alpha_composite(base, layer).convert("RGB")
    out.save(ROOT / "preview.png", "PNG", optimize=True)
    print(f"preview -> {ROOT / 'preview.png'}")


def main():
    THEME.mkdir(parents=True, exist_ok=True)
    build_background()
    build_pixmaps()
    make_icons()
    build_preview()


if __name__ == "__main__":
    main()
