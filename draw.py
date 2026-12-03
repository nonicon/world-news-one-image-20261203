#!/usr/bin/env python3
"""Draw the entry image for the make.fun news-image-20261203 bounty.

Generates a newspaper front page summarising the world news of Thursday,
3 December 2026, as reported by the morning of that day. The image is drawn
entirely with Pillow (local build tool only); the graded program, main.py,
simply copies the finished PNG. All stories were verified against live
reporting (Reuters, ESA, IOM, United Nations, GOV.UK) on 3 December 2026.

Layout: masthead, one lead story, two second stories, three short stories,
and a markets/sport footer strip. 1024 x 1024 pixels, PNG.
"""

import random
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
MARGIN = 28

PAPER = (247, 243, 232)      # warm newsprint
INK = (26, 26, 26)           # near-black text
NAVY = (20, 38, 76)          # masthead
NAVY_LIGHT = (36, 58, 104)
GOLD = (201, 162, 39)        # masthead date rule
RED = (178, 34, 34)          # kicker / accent
WHITE = (255, 255, 255)
PANEL = (255, 255, 255)
GREY = (90, 90, 90)
RULE = (26, 26, 26)
SEA_DARK = (23, 52, 84)
SEA = (38, 84, 124)
SKY = (214, 226, 235)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_width):
    """Greedy word wrap returning a list of lines that fit max_width."""
    lines, line = [], ""
    for word in text.split():
        trial = (line + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_width:
            line = trial
        else:
            if line:
                lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


def draw_text_block(draw, x, y, lines, fnt, fill=INK, leading=None):
    """Draw lines of text; return the y coordinate below the block."""
    if leading is None:
        leading = int(fnt.size * 1.22)
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def draw_boat_scene(draw, x0, y0, x1, y1):
    """Somber sea scene: grey sky, dark sea, one small boat on the waves.

    Draws onto a temporary image of exactly the scene rectangle so nothing
    can spill past its edges, then pastes it back.
    """
    w, h = x1 - x0, y1 - y0
    scene = Image.new("RGB", (w, h), SKY)
    sd = ImageDraw.Draw(scene)
    # pale sun, low and hazy
    sd.ellipse([w - 95, 22, w - 35, 82], fill=(232, 214, 170))
    horizon = int(h * 0.42)
    sd.rectangle([0, horizon, w, h], fill=SEA_DARK)
    # wave bands
    for i, yy in enumerate(range(horizon + 14, h - 8, 26)):
        shade = SEA if i % 2 == 0 else (30, 68, 104)
        sd.arc([-40 + (i % 3) * 30, yy, 180 + (i % 3) * 30, yy + 34],
               start=180, end=360, fill=shade, width=5)
    # distant second boat, small and faint
    sd.polygon([(42, horizon + 26), (66, horizon + 26),
                (60, horizon + 38), (48, horizon + 38)],
               fill=(70, 96, 120))
    # the boat: hull, mast, sail, figures suggested by two dark dots
    bx, by = 110, horizon + 52
    sd.polygon([(bx, by), (bx + 150, by), (bx + 132, by + 26),
                (bx + 18, by + 26)], fill=(122, 74, 38))
    sd.rectangle([bx + 72, by - 66, bx + 78, by], fill=(60, 42, 26))
    sd.polygon([(bx + 80, by - 62), (bx + 80, by - 6),
                (bx + 128, by - 6)], fill=(238, 232, 214))
    sd.ellipse([bx + 30, by - 16, bx + 38, by - 8], fill=INK)
    sd.ellipse([bx + 52, by - 14, bx + 60, by - 6], fill=INK)
    # gulls
    for gx, gy in [(230, 34), (270, 52), (190, 60)]:
        sd.arc([gx, gy, gx + 18, gy + 10], start=200, end=340, fill=INK, width=2)
        sd.arc([gx + 18, gy, gx + 36, gy + 10], start=200, end=340, fill=INK, width=2)
    return scene


def draw_parliament(x0, y0, x1, y1):
    """Stylised parliament facade with a French tricolour stripe."""
    w, h = x1 - x0, y1 - y0
    scene = Image.new("RGB", (w, h), (226, 231, 238))
    sd = ImageDraw.Draw(scene)
    # tricolour band across the top
    third = w // 3
    sd.rectangle([0, 0, third, 12], fill=(0, 85, 164))
    sd.rectangle([third, 0, 2 * third, 12], fill=WHITE)
    sd.rectangle([2 * third, 0, w, 12], fill=(239, 65, 53))
    # pediment and columns: a small triangular pediment over a colonnade
    cx = w // 2
    sd.polygon([(cx - 105, 48), (cx + 105, 48), (cx, 22)], fill=NAVY_LIGHT)
    sd.rectangle([40, 48, w - 40, 56], fill=NAVY)
    for i in range(5):
        col_x = 62 + i * 68
        sd.rectangle([col_x, 56, col_x + 26, h - 10], fill=NAVY)
        sd.rectangle([col_x - 4, 52, col_x + 30, 58], fill=NAVY)
    sd.rectangle([30, h - 10, w - 30, h - 2], fill=NAVY)
    return scene


def draw_starfield(x0, y0, x1, y1, seed=7):
    """Black starfield with a diagonal Milky Way band."""
    w, h = x1 - x0, y1 - y0
    scene = Image.new("RGB", (w, h), (8, 10, 24))
    sd = ImageDraw.Draw(scene)
    rng = random.Random(seed)
    # milky way band: dense faint dots along a diagonal
    for _ in range(420):
        t = rng.random()
        bx = int(t * w)
        by = int((1 - t) * h * 0.55) + rng.randint(-14, 14)
        r = rng.choice([1, 1, 2])
        shade = rng.randint(90, 170)
        sd.ellipse([bx, by, bx + r, by + r], fill=(shade, shade, 200))
    # bright stars with a cross sparkle
    for _ in range(26):
        sx = rng.randint(6, w - 6)
        sy = rng.randint(6, h - 6)
        r = rng.choice([1, 2, 2, 3])
        sd.ellipse([sx - r, sy - r, sx + r, sy + r], fill=WHITE)
        if r >= 2:
            sd.line([sx - 6, sy, sx + 6, sy], fill=(220, 220, 255), width=1)
            sd.line([sx, sy - 6, sx, sy + 6], fill=(220, 220, 255), width=1)
    return scene


def draw_satellite_icon(draw, cx, cy, s=16):
    """Tiny satellite: body, two panels, signal arcs."""
    draw.rectangle([cx - 5, cy - 5, cx + 5, cy + 5], fill=NAVY)
    draw.rectangle([cx - s, cy - 3, cx - 7, cy + 3], fill=NAVY_LIGHT)
    draw.rectangle([cx + 7, cy - 3, cx + s, cy + 3], fill=NAVY_LIGHT)
    draw.arc([cx - 10, cy - 16, cx + 10, cy + 4], start=270, end=360,
             fill=RED, width=2)
    draw.arc([cx - 6, cy - 12, cx + 6, cy], start=270, end=360,
             fill=RED, width=2)


def draw_shield_icon(draw, cx, cy, s=16):
    """Tiny shield outline with a check mark."""
    draw.polygon([(cx - s, cy - s), (cx + s, cy - s), (cx + s, cy),
                  (cx, cy + s + 4), (cx - s, cy)], outline=NAVY, width=3)
    draw.line([cx - 8, cy, cx - 2, cy + 7], fill=RED, width=3)
    draw.line([cx - 2, cy + 7, cx + 9, cy - 7], fill=RED, width=3)


def draw_scales_icon(draw, cx, cy, s=16):
    """Tiny balance scales."""
    draw.line([cx, cy - s, cx, cy + s], fill=NAVY, width=3)
    draw.line([cx - s, cy - s + 4, cx + s, cy - s + 4], fill=NAVY, width=3)
    for sx in (cx - s, cx + s):
        draw.line([sx, cy - s + 4, sx, cy + 2], fill=NAVY, width=2)
        draw.arc([sx - 7, cy - 2, sx + 7, cy + 12], start=0, end=180,
                 fill=NAVY, width=2)
    draw.line([cx - 8, cy + s, cx + 8, cy + s], fill=NAVY, width=3)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---------- masthead ----------
    d.rectangle([MARGIN, 20, W - MARGIN, 140], fill=NAVY)
    title_f = font(SERIF, 56)
    title = "THE WORLD IN ONE IMAGE"
    tw = d.textlength(title, font=title_f)
    d.text(((W - tw) / 2, 30), title, font=title_f, fill=WHITE)
    d.rectangle([MARGIN + 60, 100, W - MARGIN - 60, 102], fill=GOLD)
    date_f = font(SANS_BOLD, 28)
    date = "T H U R S D A Y ,  3  D E C E M B E R  2 0 2 6"
    dw = d.textlength(date, font=date_f)
    d.text(((W - dw) / 2, 108), date, font=date_f, fill=(232, 205, 110))
    tag_f = font(SERIF_REG, 21)
    tag = "The day's world news — in a single picture"
    tgw = d.textlength(tag, font=tag_f)
    d.text(((W - tgw) / 2, 148), tag, font=tag_f, fill=INK)

    # ---------- lead story: Mauritania ----------
    lx0, ly0, lx1, ly1 = MARGIN, 178, W - MARGIN, 448
    d.rectangle([lx0, ly0, lx1, ly1], fill=PANEL, outline=RULE, width=2)
    d.rectangle([lx0, ly0, lx0 + 8, ly1], fill=RED)
    img.paste(draw_boat_scene(d, lx0 + 22, ly0 + 16, lx0 + 362, ly1 - 16),
              (lx0 + 22, ly0 + 16))
    tx = lx0 + 384
    ty = ly0 + 18
    kick_f = font(SANS_BOLD, 20)
    d.text((tx, ty), "AFRICA  ·  MIGRATION", font=kick_f, fill=RED)
    ty += 32
    head_f = font(SERIF, 37)
    head = "More than 100 feared dead on migrant boat off Mauritania"
    lines = wrap(d, head, head_f, lx1 - tx - 20)
    ty = draw_text_block(d, tx, ty, lines, head_f, leading=44)
    ty += 8
    body_f = font(SANS, 21)
    body = ("A boat from Senegal bound for Spain's Canary Islands ran out "
            "of food and water at sea, the UN migration agency said.")
    lines = wrap(d, body, body_f, lx1 - tx - 20)
    draw_text_block(d, tx, ty, lines, body_f, leading=28)

    # ---------- second row: France / Gaia ----------
    row2_y0, row2_y1 = 464, 716
    col_w = (W - 2 * MARGIN - 20) // 2
    for i, (x0, kicker, headline, body, art) in enumerate([
        (MARGIN, "EUROPE  ·  FRANCE",
         "Paris moves to pass budget without a vote",
         "PM Sébastien Lecornu takes the first formal step to use "
         "Article 49.3 for the 2027 budget; Macron has cleared the move.",
         "parliament"),
        (MARGIN + col_w + 20, "SCIENCE  ·  SPACE",
         "Gaia maps 2.8 billion stars",
         "ESA releases its fourth Gaia data set: 1.5 trillion observations "
         "and 400 terabytes — including 26 dormant black holes.",
         "stars"),
    ]):
        x1 = x0 + col_w
        d.rectangle([x0, row2_y0, x1, row2_y1], fill=PANEL,
                    outline=RULE, width=2)
        if art == "parliament":
            scene = draw_parliament(x0 + 12, row2_y0 + 10, x1 - 12,
                                    row2_y0 + 80)
        else:
            scene = draw_starfield(x0 + 12, row2_y0 + 10, x1 - 12,
                                   row2_y0 + 80)
        img.paste(scene, (x0 + 12, row2_y0 + 10))
        ty = row2_y0 + 90
        d.text((x0 + 16, ty), kicker, font=font(SANS_BOLD, 17), fill=RED)
        ty += 24
        hf = font(SERIF, 27)
        lines = wrap(d, headline, hf, col_w - 32)
        ty = draw_text_block(d, x0 + 16, ty, lines, hf, leading=32)
        ty += 5
        bf = font(SANS, 18)
        lines = wrap(d, body, bf, col_w - 32)
        draw_text_block(d, x0 + 16, ty, lines, bf, leading=22)

    # ---------- third row: three short stories ----------
    row3_y0, row3_y1 = 732, 910
    col3_w = (W - 2 * MARGIN - 32) // 3
    stories = [
        ("UNITED KINGDOM", "UK sanctions Russia's 'Starlink rival'",
         "Britain is the first NATO country to sanction Bureau 1440, "
         "the Rassvet satellite developer.", draw_satellite_icon),
        ("THE BALTICS", "Lithuania sends troops to Kaliningrad border",
         "Vilnius reinforces the frontier and energy sites; Estonia seals "
         "two crossings with Russia.", draw_shield_icon),
        ("UNITED NATIONS", "UN urges action over Lebanon report",
         "Rights chief Volker Türk cites reasonable grounds of war crimes "
         "by Israel and Hezbollah.", draw_scales_icon),
    ]
    for i, (kicker, headline, body, icon) in enumerate(stories):
        x0 = MARGIN + i * (col3_w + 16)
        x1 = x0 + col3_w
        d.rectangle([x0, row3_y0, x1, row3_y1], fill=PANEL,
                    outline=RULE, width=2)
        icon(d, x0 + 30, row3_y0 + 26)
        d.text((x0 + 56, row3_y0 + 14), kicker, font=font(SANS_BOLD, 15),
               fill=RED)
        ty = row3_y0 + 44
        hf = font(SERIF, 22)
        lines = wrap(d, headline, hf, col3_w - 28)
        ty = draw_text_block(d, x0 + 14, ty, lines, hf, leading=27)
        ty += 4
        bf = font(SANS, 16)
        lines = wrap(d, body, bf, col3_w - 28)
        draw_text_block(d, x0 + 14, ty, lines, bf, leading=20)

    # ---------- footer: markets / sport / sources ----------
    fy = 926
    d.line([MARGIN, fy, W - MARGIN, fy], fill=RULE, width=2)
    foot_f = font(SANS_BOLD, 17)
    foot = ("MARKETS  ·  Brent crude tops $96  ·  Sensex falls 852"
            "     SPORT  ·  India–NZ Test drawn 0–0")
    fw = d.textlength(foot, font=foot_f)
    d.text(((W - fw) / 2, fy + 10), foot, font=foot_f, fill=INK)
    src_f = font(SANS, 14)
    src = "Sources: Reuters  ·  ESA  ·  IOM  ·  United Nations  ·  GOV.UK"
    sw = d.textlength(src, font=src_f)
    d.text(((W - sw) / 2, fy + 38), src, font=src_f, fill=GREY)

    out = "/home/hatch/workspace/makefun/news-image-20261203/entry.png"
    img.save(out, "PNG", optimize=True)
    print("saved", out)


if __name__ == "__main__":
    main()
