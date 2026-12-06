#!/usr/bin/env python3
"""Render entry.png for News Image 5 Dec 2026, v7 clean-anchor pass.

1024x1024 newspaper front page: masthead, Fort Hood hero, 3-anchor rail,
2 large anchors, 3 photo panels, 18 briefs, numbers strip, footer.
27 stories, 6 continents. Every headline sits on a solid dark band and
is sized to stay readable when the page is downscaled to 300px wide.
Labels carry one key figure in at most 8 words. The hero is framed in
scheduled tense; the jobs figure is written in words.
"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

HERE = os.path.dirname(os.path.abspath(__file__))
SCENES = os.path.join(HERE, "..", "news-image-20261205-scenes")
OUT = os.path.join(HERE, "entry.png")

W = H = 1024
MARGIN = 16
CONTENT_W = W - 2 * MARGIN          # 992
GUT = 12

PAPER = (247, 243, 234)
INK = (20, 20, 20)
BAND = (22, 22, 24)
HERO_BAND = (140, 24, 32)
WHITE = (255, 255, 255)
GRAY = (96, 92, 84)
RULE = (140, 24, 32)

SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SANS_R = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
COND_B = "/usr/share/fonts/truetype/noto/NotoSans-CondensedBold.ttf"
COND_R = "/usr/share/fonts/truetype/noto/NotoSans-Condensed.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def text_w(draw, s, fnt):
    return draw.textbbox((0, 0), s, font=fnt)[2]


def fit_size(draw, s, path, start, max_w, floor):
    """Largest size <= start whose width fits max_w; never below floor."""
    size = start
    while size > floor and text_w(draw, s, font(path, size)) > max_w:
        size -= 1
    return size


def cover_crop(im, tw, th, focus_y=0.42):
    """Resize+crop image to cover tw x th, keeping the subject band."""
    r = max(tw / im.width, th / im.height)
    im2 = im.resize((max(tw, int(im.width * r + 0.5)),
                     max(th, int(im.height * r + 0.5))), Image.LANCZOS)
    x = (im2.width - tw) // 2
    y = int((im2.height - th) * focus_y)
    return im2.crop((x, y, x + tw, y + th))


def load_scene(name, tw, th, focus_y=0.42):
    im = Image.open(os.path.join(SCENES, name)).convert("RGB")
    im = cover_crop(im, tw, th, focus_y)
    im = ImageEnhance.Brightness(im).enhance(1.04)
    im = ImageEnhance.Color(im).enhance(1.05)
    return im


def band_headline(draw, x, y, w, h, text, size, band_color=BAND,
                  path=COND_B, center=False):
    """Solid band with a one-line light headline, vertically centred."""
    draw.rectangle([x, y, x + w - 1, y + h - 1], fill=band_color)
    fnt = font(path, size)
    bb = draw.textbbox((0, 0), text, font=fnt)
    if center:
        tx = x + (w - (bb[2] - bb[0])) // 2 - bb[0]
    else:
        tx = x + 9 - bb[0]
    ty = y + (h - (bb[3] - bb[1])) // 2 - bb[1]
    draw.text((tx, ty), text, font=fnt, fill=WHITE)
    return text_w(draw, text, fnt)


def label_line(draw, x, y, w, label, source, label_size=20):
    """Key-figure label left, source tag right, on one line."""
    sf = font(COND_R, 13)
    sw = text_w(draw, source, sf)
    size = fit_size(draw, label, COND_B, label_size, w - sw - 16, 17)
    draw.text((x + 2, y), label, font=font(COND_B, size), fill=INK)
    draw.text((x + w - sw - 2, y + (size - 13)), source, font=sf, fill=GRAY)
    return size


def photo_panel(img, draw, x, y, w, photo_h, band_h, headline, h_size,
                label, source, scene, focus_y=0.42, label_size=20):
    """Photo with headline band overlaid at its foot + label line below."""
    img.paste(load_scene(scene, w, photo_h, focus_y), (x, y))
    size = fit_size(draw, headline, COND_B, h_size, w - 18, 22)
    band_headline(draw, x, y + photo_h - band_h, w, band_h, headline, size)
    label_line(draw, x, y + photo_h + 3, w, label, source, label_size)
    return photo_h + 3 + label_size + 4


def brief_cell(draw, x, y, w, headline, label, source):
    """Three-line stack: headline band, label line, source tag on its
    own line beneath the label (never sharing the label's line)."""
    size = fit_size(draw, headline, COND_B, 24, w - 18, 22)
    if text_w(draw, headline, font(COND_B, size)) > w - 10:
        print(f"WARN headline clipped: {headline}")
    band_headline(draw, x, y, w, 24, headline, size)
    lsize = fit_size(draw, label, COND_B, 19, w - 8, 17)
    draw.text((x + 2, y + 24), label, font=font(COND_B, lsize), fill=INK)
    sf = font(COND_R, 13)
    sw = text_w(draw, source, sf)
    draw.text((x + w - sw - 2, y + 50), source, font=sf, fill=GRAY)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    x0 = MARGIN
    y = 8

    # ---- Masthead ------------------------------------------------------
    title = "THE WORLD IN ONE DAY"
    tf = font(SERIF_B, 44)
    tw = text_w(d, title, tf)
    d.text(((W - tw) // 2, y), title, font=tf, fill=INK)
    y += 47
    date = "SATURDAY 5 DECEMBER 2026 · 27 STORIES · 6 CONTINENTS"
    df = font(SANS_B, 20)
    dw = text_w(d, date, df)
    d.text(((W - dw) // 2, y), date, font=df, fill=(60, 56, 50))
    y += 22
    d.rectangle([x0, y, x0 + CONTENT_W - 1, y + 3], fill=RULE)
    y += 6

    # ---- Hero: Fort Hood (scheduled tense) -----------------------------
    hero_photo_h, hero_band_h = 114, 44
    img.paste(load_scene("forthood.jpg", CONTENT_W, hero_photo_h, 0.30),
              (x0, y))
    band_headline(d, x0, y + hero_photo_h - hero_band_h, CONTENT_W,
                  hero_band_h, "EXECUTION SET FOR SATURDAY", 42,
                  band_color=HERO_BAND, center=True)
    y += hero_photo_h + 3
    label_line(d, x0, y, CONTENT_W, "Stay denied Fri; squad set 13:00 CT",
               "AP · 5 Dec", 21)
    y += 24
    stat = "13 KILLED IN 2009 · FIRST IN 65 YEARS · FIRST FIRING SQUAD SINCE 1945"
    sf = font(COND_B, 21)
    sw = text_w(d, stat, sf)
    d.text(((W - sw) // 2, y), stat, font=sf, fill=HERO_BAND)
    y += 23

    # ---- Rail: 3 anchors -----------------------------------------------
    col3 = (CONTENT_W - 2 * GUT) // 3        # 322
    rail = [
        ("KYIV UNDER BALLISTIC FIRE", "2 killed, 10 hurt overnight",
         "Kyiv mayor · 5 Dec", "kyiv.jpg", 0.38),
        ("BITCOIN BELOW $50,000", "Fear 4; $970M liquidated",
         "CoinGlass · 4 Dec", "bitcoin.jpg", 0.40),
        ("6,000 JOBS LOST", "Jobless 4.0%; +90k expected",
         "BLS · 4 Dec", "jobs.jpg", 0.40),
    ]
    for i, (h, lab, src, sc, fy) in enumerate(rail):
        photo_panel(img, d, x0 + i * (col3 + GUT), y, col3, 105, 31,
                    h, 30, lab, src, sc, focus_y=fy)
    y += 105 + 3 + 20 + 4 + 4

    # ---- Large row: 2 anchors ------------------------------------------
    col2 = (CONTENT_W - GUT) // 2            # 490
    large = [
        ("BLAST KILLS 5 AT SAROV", "Nuclear centre; no radiation threat",
         "BBC · 4 Dec", "sarov-v3.jpg", 0.85),
        ("HOSTAGES AT REKO DIQ MINE", "3–4 held; BLF claims 20+ unconfirmed",
         "Reuters · 4 Dec", "reko-diq.jpg", 0.50),
    ]
    for i, (h, lab, src, sc, fy) in enumerate(large):
        photo_panel(img, d, x0 + i * (col2 + GUT), y, col2, 105, 31,
                    h, 30, lab, src, sc, focus_y=fy)
    y += 105 + 3 + 20 + 4 + 4

    # ---- Photo row: 3 panels -------------------------------------------
    photos = [
        ("IRAN CLAIMS 3 TANKERS MINED", "Unconfirmed; Glasgow hit 2 Dec",
         "UKMTO · 4 Dec", "hormuz.jpg", 0.45),
        ("GAZA TENT CITIES IN CRISIS", "Storms: 71 schools, 534 tents",
         "WAFA · 4 Dec", "gaza.jpg", 0.45),
        ("CHESS GAME 9 DRAWN", "Sindarov leads Gukesh 5–3",
         "FIDE · 5 Dec",
         "media-generation-chess-board-v5-0-2084ce26-b0f1-45a7-a833-ffb9c6ae6c5b.jpg",
         0.50),
    ]
    for i, (h, lab, src, sc, fy) in enumerate(photos):
        photo_panel(img, d, x0 + i * (col3 + GUT), y, col3, 78, 29,
                    h, 27, lab, src, sc, focus_y=fy, label_size=20)
    y += 78 + 3 + 20 + 4 + 5

    # ---- Briefs: 4 cols x 5 rows (18 briefs + Saturday watch box) ------
    col4 = (CONTENT_W - 3 * GUT) // 4        # 239
    briefs = [
        ("ITALY TRAINS HALTED", "70,000 hit; metro halted", "ENAC · 4 Dec"),
        ("DUTERTE TESTIFIES", "Denies 817.87M peso claim", "PNA · 4 Dec"),
        ("INDIA HIKES RATE TO 6%", "Half-point rise surprises", "RBI · 4 Dec"),
        ("SUDAN: UAE ACCUSED", "Report: RSF arms via Berbera", "MEE · 4 Dec"),
        ("BOLTON GETS 6 MONTHS", "Plus $2.25M secrets fine", "Reuters · 4 Dec"),
        ("GONZÁLEZ COMES HOME", "Pilgrimage set Saturday", "BBC · 5 Dec"),
        ("TALKS MOVE TO MIAMI", "Dmitriev due Saturday", "Reuters · 5 Dec"),
        ("52+ KILLED IN NIGERIA", "52+ dead; 200 homes burned", "AFP · 4 Dec"),
        ("F-16 DOWN, PILOT SAFE", "Pentagon suspects missile", "AP · 4 Dec"),
        ("GAMBIA'S MARBLE VOTE", "1,146,474 vote; 1,773 stations", "IEC · 5 Dec"),
        ("EBOLA: 12,254 CASES", "First vaccine doses given", "Health min. · 4 Dec"),
        ("15 DEAD IN ODISHA", "Bootleg liquor suspected", "Indian press · 5 Dec"),
        ("YOON SENTENCE CUT", "Drone case: 30 yrs to 23", "Seoul court · 4 Dec"),
        ("NETANYAHU: PROBE YES", "First state probe, Oct 7", "Israeli press · 4 Dec"),
        ("BEIRUT ANGER RALLY", "Grenade injures soldiers", "Al Jazeera · 5 Dec"),
        ("SAUDI DOWNS MISSILE", "Missile aimed at Riyadh", "SPA · 4 Dec"),
        ("BOUGAINVILLE BID LOST", "Parliament votes 81–25", "Reuters · 4 Dec"),
        ("F1 QUALIFYING TODAY", "Antonelli champion, 427 pts", "F1 · 5 Dec"),
    ]
    row_h = 68
    for i, (h, lab, src) in enumerate(briefs):
        cx = x0 + (i % 4) * (col4 + GUT)
        cy = y + (i // 4) * row_h
        brief_cell(d, cx, cy, col4, h, lab, src)
    # Saturday watch box spans the last two cells of row 5.
    wx = x0 + 2 * (col4 + GUT)
    wy = y + 4 * row_h
    ww = 2 * col4 + GUT
    d.rectangle([wx, wy, wx + ww - 1, wy + 65], outline=RULE, width=2)
    wf = font(SANS_B, 19)
    d.text((wx + 10, wy + 9), "SATURDAY WATCH", font=wf, fill=HERO_BAND)
    wl = font(COND_R, 17)
    d.text((wx + 10, wy + 37),
           "13:00 CT Fort Hood · Dmitriev in Miami · F1 qualifying",
           font=wl, fill=INK)
    y += 5 * row_h + 3

    # ---- Numbers strip + footer ----------------------------------------
    strip = ("65 YEARS · 6,000 JOBS LOST · FEAR 4 · 5 DEAD SAROV · "
             "81–25 VOTE · 12,254 CASES")
    d.rectangle([x0, y, x0 + CONTENT_W - 1, y + 30], fill=BAND)
    nf = font(COND_B, 21)
    nw = text_w(d, strip, nf)
    d.text(((W - nw) // 2, y + 5), strip, font=nf, fill=WHITE)
    y += 34
    foot = ("All stories dated 4–5 Dec 2026 · Sources beside each story · "
            "Europe · Asia · Africa · N. America · S. America · Oceania")
    ff = font(SANS_R, 14)
    fw = text_w(d, foot, ff)
    d.text(((W - fw) // 2, y), foot, font=ff, fill=GRAY)
    y += 18
    print(f"layout ends at y={y} (canvas {H})")

    with open(OUT, "wb") as f:
        img.save(f, "PNG", optimize=True)
    os.chmod(OUT, 0o644)
    print(f"wrote {OUT}: {os.path.getsize(OUT)} bytes, {img.size}")


if __name__ == "__main__":
    main()
