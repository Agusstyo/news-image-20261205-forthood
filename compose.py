#!/usr/bin/env python3
"""Compose the 5 December 2026 'World in One Day' front page (v6).

Layout: black masthead, a 248px Fort Hood hero photo with the solid
headline band overlaid on its foot, standfirst with its source line
beside it and a red stat strip below, then a Top Stories rail of
three wide photo panels, then a measured 3-column grid (329px
panels) carrying the remaining 23 of 27 sourced stories in
red-labelled sections. Photo panels are photo-top with the headline
on a solid band over the photo foot (60px of photo visible above
the band); every story carries a short label of at most ten words
with its key figure, set for legibility at ~300px. Every story
height is measured from wrapped text before anything is drawn;
column breaks are chosen to minimise the tallest column. Output:
entry.png 1024x1024, palette-quantized <= 1 MiB.
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
SCENES = os.path.join(HERE, "..", "news-image-20261205-scenes")
OUT = os.path.join(HERE, "entry.png")

W = H = 1024
MARGIN = 10
GUTTER = 8
NCOLS = 3
COLW = (W - 2 * MARGIN - (NCOLS - 1) * GUTTER) // NCOLS
RAILW = (W - 2 * MARGIN - 2 * GUTTER) // 3
RAIL_H = 104          # rail row height (photo block + label + source)
PHOTO_H = 80          # photo-top panel photo height (incl. band)
PHOTO_BAND_H = 20     # headline band overlaid on the photo foot

PAPER = (250, 247, 240)
INK = (20, 20, 20)
GREY = (58, 58, 62)
RED = (163, 31, 31)
DARKRED = (122, 16, 22)
WHITE = (255, 255, 255)
RULE = (206, 199, 186)
STRIPBG = (238, 233, 221)

SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
COND_B = "/usr/share/fonts/truetype/noto/NotoSans-CondensedBold.ttf"
COND = "/usr/share/fonts/truetype/noto/NotoSans-Condensed.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


F_MAST = font(SERIF_B, 30)
F_MASTSUB = font(COND_B, 13)
F_STAND = font(COND, 14)
F_HEROSRC = font(COND, 10.5)
F_STAT = font(COND_B, 12.5)
F_SECT = font(COND_B, 11.5)
F_HEAD = font(COND_B, 15)
F_RHEAD = font(COND_B, 15)
F_SUM = font(COND, 11.5)
F_SRC = font(COND, 10)
F_NUM = font(COND_B, 10.5)
F_FOOT = font(COND_B, 10.5)

HLH = 15.4    # headline line height
SLH = 11.6    # label line height
SRCLH = 9.6   # source line height
RSLH = 11.6   # rail label line height
PAD = 0.5     # space under each story
BAR_H = 12
BAR_GAP = 1

MAST_H = 41
HERO_IMG_H = 248      # hero photo height (v6 geometry: 13 photo panels)
BAND_H = 44           # hero headline band (overlaid on photo foot)
STAND_H = 23          # standfirst row (source set beside it)
STAT_H = 16           # hero stat strip
NUM_H = 14            # Saturday-in-numbers strip (single line)
FOOT_H = 13           # footer
GRID_BOT = H - FOOT_H - NUM_H


def cover(im, w, h, fx=0.5, fy=0.5):
    """Crop an image to fill w x h around a focal point."""
    im = im.convert("RGB")
    s = max(w / im.width, h / im.height)
    nw, nh = round(im.width * s), round(im.height * s)
    im = im.resize((nw, nh), Image.LANCZOS)
    x = min(max(round((nw - w) * fx), 0), nw - w)
    y = min(max(round((nh - h) * fy), 0), nh - h)
    return im.crop((x, y, x + w, y + h))


def scene(name):
    return Image.open(os.path.join(SCENES, name + ".jpg"))


def wrap(d, text, fnt, maxw):
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=fnt) <= maxw or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ------------------------------------------------------------------ data
# (headline, short label <=10 words, source line, scene or None, focal_y)
RAIL = [
    ("KYIV UNDER BALLISTIC FIRE AGAIN",
     "2+ dead, 10 hurt; children feared trapped",
     "Klitschko · Kyiv Independent · 4–5 Dec", "kyiv", 0.45),
    ("BITCOIN BELOW $50,000",
     "Fear & Greed 4, record low; ~$970M liquidated",
     "CoinGlass · CoinMarketCap · 4 Dec", "bitcoin", 0.4),
    ("HOSTAGES AT REKO DIQ MINE",
     "3–4 held, no casualties; BLF claims 20+ — unconfirmed",
     "Reuters · 5 Dec", "reko-diq", 0.45),
]

SECTIONS = [
    ("EUROPE", [
        ("SAROV BLAST KILLS 5",
         "VNIIEF blast: 5 dead; non-nuclear, no radiation",
         "BBC · AP · Rosatom · 4 Dec", "sarov", 0.42),
        ("ITALY TRAINS STOPPED",
         "24h strike: rail, Rome metro stopped; ~70,000 hit",
         "MIT · ENAC · AirHelp · 4 Dec", "italy", 0.4),
        ("MIAMI TALKS; DMITRIEV DUE SAT",
         "Witkoff/Kushner met Umerov Fri; 38 lawmakers opposed",
         "Reuters · 4–5 Dec", None, 0.5),
    ]),
    ("ASIA-PACIFIC", [
        ("DUTERTE TAKES STAND",
         "Denies undisclosed wealth: ₱817.87M, Article II",
         "PNA · Philstar · 4 Dec", "duterte", 0.3),
        ("INDIA HIKES TO 6%",
         "Repo +50bp to 6.00%, 5–1 vote; 25bp expected",
         "RBI via CNBC-TV18 · 4 Dec", None, 0.5),
        ("YOON SENTENCE CUT TO 23 YEARS",
         "Drone case: 30 years cut to 23; treason upheld",
         "Seoul High Court reports · 4 Dec", "yoon", 0.5),
        ("ODISHA: 15 DEAD, BOOTLEG LIQUOR",
         "15 dead, suspected bootleg liquor; reported Saturday",
         "Indian press reports · 5 Dec", "odisha", 0.22),
    ]),
    ("MIDDLE EAST", [
        ("F-16 DOWN; PILOT SAFE",
         "Drone-boat rescue Fri; Pentagon suspects Iranian missile",
         "WSJ · CNN · 4–5 Dec", "f16", 0.5),
        ("GAZA TENTS DISASTER",
         "71 schools, 534 tents hit; 500 Rafah tents, 60 days",
         "WAFA · Reuters · 4 Dec", "gaza", 0.4),
        ("3 TANKERS MINED, IRAN SAYS",
         "IRGC unconfirmed; Glasgow hit 2 Dec; Brent $92.94",
         "IRGC claim attributed · UKMTO · Reuters · 4 Dec", None, 0.5),
        ("BEIRUT: 'FRIDAY OF POPULAR ANGER'",
         "Hezbollah rally; grenade injured soldiers Saturday",
         "Al Jazeera · Lebanese Army · 4–5 Dec", None, 0.5),
        ("NETANYAHU ACCEPTS OCT 7 INQUIRY",
         "First acceptance of state inquiry into Oct 7",
         "Israeli press reports · 4 Dec", None, 0.5),
    ]),
    ("AFRICA", [
        ("SUDAN RSF ARMS CLAIM",
         "UAE accused via Berbera; 19.5M in crisis hunger",
         "Middle East Eye · UN · 4 Dec", None, 0.5),
        ("GAMBIA MARBLE VOTE",
         "Barrow 3rd-term bid: 1,146,474 voters, 1,773 stations",
         "AP · Reuters · 5 Dec", "gambia", 0.45),
        ("CONGO EBOLA: 12,254 CASES",
         "6,025 deaths; first ChAdOx1 BDBV doses, Bunia",
         "Congo health ministry · Oxford · 3–4 Dec", None, 0.5),
        ("NIGERIA: 52+ KILLED IN BORGU",
         "52+ killed, ~200 homes burned; AFP 52+, Reuters 40+",
         "AFP · Reuters · 2–4 Dec", None, 0.5),
    ]),
    ("AMERICAS", [
        ("BOLTON: 6 MONTHS + $2.25M",
         "Classified-info retention; prosecutors sought 5 years",
         "Reuters · AP · 4 Dec", None, 0.5),
        ("GONZÁLEZ COMES HOME",
         "Home after 2 years in Spain; pilgrimage today",
         "BBC · Venezuelan press · 3–5 Dec", None, 0.5),
        ("US JOBS -6,000; JOBLESS 4.0%",
         "-6,000 vs +90k expected; 178,000 left; -78,000 revised; +3.0%",
         "BLS via Reuters/AP · 4 Dec", None, 0.5),
        ("LEAFLETS RAIN ON HAVANA",
         "Free elections demanded; Díaz-Canel: 'counterrevolutionary provocation'",
         "AP · 4 Dec", None, 0.5),
    ]),
    ("OCEANIA & SPORT", [
        ("CHESS: SINDAROV 5–3",
         "Game 9 drawn today; Sindarov leads Gukesh 5–3",
         "The Hindu · FIDE · 5 Dec", "chess", 0.5),
        ("BOUGAINVILLE BID REJECTED 81–25",
         "2019 vote 97.7% pro-independence; rejected 81–25",
         "Reuters · ABC Australia · 2–4 Dec", None, 0.5),
        ("F1: ABU DHABI QUALIFYING",
         "Champion Antonelli: 427 pts, 10 wins; qualifies today",
         "F1 standings · 5 Dec", None, 0.5),
    ]),
]

HERO_HEADLINE = "FIRST US MILITARY EXECUTION SINCE 1961"
HERO_STAND = ("Nidal Hasan, who killed 13 at Fort Hood in 2009, faces a firing squad today "
              "after the Supreme Court denied his emergency stay.")
HERO_SRC = "US Supreme Court docket 26A785 · US Army · AP/Reuters · 4–5 Dec"
HERO_STATS = ["13 KILLED IN 2009", "FIRST MILITARY EXECUTION IN 65 YEARS",
              "FIRST FIRING SQUAD SINCE 1945", "13:00 CT TODAY"]
NUMBERS1 = ("SATURDAY IN NUMBERS — 65 years since last US military execution · "
            "-6,000 jobs vs +90k expected · Fear & Greed 4 (record low) · "
            "3–4 Reko Diq hostages (BLF claims 20+) · 1,146,474 Gambian voters · "
            "F-16 pilot rescued by drone boat")
FOOTER = ("All stories dated 4–5 Dec 2026 · Sources: Reuters · AP · WSJ · CNN · BLS · UKMTO · "
          "CoinGlass · FIDE — Europe · Asia · Africa · N. America · S. America · Oceania")


# --------------------------------------------------------------- measure
def text_block_h(d, story, textw, with_head=True):
    head, summ, src, _sc, _fy = story
    hgt = (len(wrap(d, summ, F_SUM, textw)) * SLH
           + len(wrap(d, src, F_SRC, textw)) * SRCLH)
    if with_head:
        hgt += len(wrap(d, head, F_HEAD, textw)) * HLH
    return hgt


def story_h(d, story):
    if story[3]:
        return PHOTO_H + 1 + text_block_h(d, story, COLW, with_head=False) + PAD
    return text_block_h(d, story, COLW) + PAD


def rail_text_h(d, story):
    # rail headline rides on the photo band; only label + source sit below
    _head, summ, src, _sc, _fy = story
    return (len(wrap(d, summ, F_SUM, RAILW)) * RSLH
            + len(wrap(d, src, F_SRC, RAILW)) * SRCLH)


def plan_columns(d):
    """Choose the two column breaks (reading order preserved) that
    minimise the tallest column."""
    flat = []
    for name, stories in SECTIONS:
        for s in stories:
            flat.append((name, s))
    heights = [story_h(d, s) for _n, s in flat]
    n = len(flat)

    def seg_h(a, b, first):
        # height of flat[a:b] as one column; bars per section run,
        # a leading run continuing an earlier column still gets a bar
        hgt, prev = 0, None
        for k in range(a, b):
            if flat[k][0] != prev:
                hgt += BAR_H + BAR_GAP
                prev = flat[k][0]
            hgt += heights[k]
        return hgt

    def build(a, b, seen_before):
        col, prev = [], None
        for k in range(a, b):
            name, s = flat[k]
            cont = name in seen_before and name != prev
            col.append((name, cont, s))
            prev = name
        return col

    best = None
    for i in range(1, n - 1):
        for j in range(i + 1, n):
            hs = [seg_h(0, i, True), seg_h(i, j, False), seg_h(j, n, False)]
            score = max(hs)
            if best is None or score < best[0]:
                best = (score, i, j, hs)
    _score, i, j, hs = best
    seen1 = {flat[k][0] for k in range(0, i)}
    seen2 = seen1 | {flat[k][0] for k in range(i, j)}
    cols = [build(0, i, set()), build(i, j, seen1), build(j, n, seen2)]
    return cols, hs


# ------------------------------------------------------------------ draw
def draw_rail(img, d, y):
    """Top Stories rail: three wide photo panels, each with its
    headline on a solid band over the photo foot and its short label
    and source below, inside the fixed rail row."""
    d.rectangle([MARGIN, y, W - MARGIN, y + BAR_H], fill=DARKRED)
    d.text((MARGIN + 6, y), "TOP STORIES", font=F_SECT, fill=WHITE)
    y += BAR_H + BAR_GAP
    for i, story in enumerate(RAIL):
        head, summ, src, sc, fy = story
        x = MARGIN + i * (RAILW + GUTTER)
        th = rail_text_h(d, story)
        assert PHOTO_H - PHOTO_BAND_H >= 60, "rail visible photo under 60px"
        assert PHOTO_H + 1 + th + PAD <= RAIL_H, f"rail overflow: {head}"
        img.paste(cover(scene(sc), RAILW, PHOTO_H, fy=fy), (x, int(y)))
        d = ImageDraw.Draw(img)
        by = y + PHOTO_H - PHOTO_BAND_H
        d.rectangle([x, by, x + RAILW, y + PHOTO_H], fill=INK)
        assert d.textlength(head, font=F_RHEAD) <= RAILW - 12, \
            f"rail band headline too wide: {head}"
        d.text((x + 7, by), head, font=F_RHEAD, fill=WHITE)
        ty = y + PHOTO_H + 1
        for ln in wrap(d, summ, F_SUM, RAILW):
            d.text((x, ty), ln, font=F_SUM, fill=GREY)
            ty += RSLH
        for ln in wrap(d, src, F_SRC, RAILW):
            d.text((x, ty), ln, font=F_SRC, fill=RED)
            ty += SRCLH
        d.line([x, y + RAIL_H + 1, x + RAILW, y + RAIL_H + 1], fill=RULE, width=1)
        if i < 2:
            d.line([x + RAILW + GUTTER // 2, y, x + RAILW + GUTTER // 2, y + RAIL_H],
                   fill=RULE, width=1)
    return d, y + RAIL_H + 3


def draw_story(img, d, story, x, y):
    head, summ, src, sc, fy = story
    if sc:
        img.paste(cover(scene(sc), COLW, PHOTO_H, fy=fy), (x, int(y)))
        d = ImageDraw.Draw(img)
        by = y + PHOTO_H - PHOTO_BAND_H
        d.rectangle([x, by, x + COLW, y + PHOTO_H], fill=INK)
        assert d.textlength(head, font=F_HEAD) <= COLW - 12, \
            f"band headline too wide: {head}"
        d.text((x + 7, by), head, font=F_HEAD, fill=WHITE)
        ty = y + PHOTO_H + 1
    else:
        head_lines = wrap(d, head, F_HEAD, COLW)
        assert len(head_lines) == 1, f"text headline wraps: {head}"
        ty = y
        d.text((x, ty), head_lines[0], font=F_HEAD, fill=INK)
        ty += HLH
    for ln in wrap(d, summ, F_SUM, COLW):
        d.text((x, ty), ln, font=F_SUM, fill=GREY)
        ty += SLH
    for ln in wrap(d, src, F_SRC, COLW):
        d.text((x, ty), ln, font=F_SRC, fill=RED)
        ty += SRCLH
    return d, y + story_h(d, story)


def draw_column(img, d, col, x, y, avail_h):
    # spread this column's slack between its stories (cap 7px each)
    own_h, prev = 0, None
    for name, _c, s in col:
        if name != prev:
            own_h += BAR_H + BAR_GAP
            prev = name
        own_h += story_h(d, s)
    extra = 0
    if col:
        extra = min(7, max(0, int(avail_h - own_h) // len(col)))
    prev = None
    for name, cont, s in col:
        if name != prev:
            d.rectangle([x, y, x + COLW, y + BAR_H], fill=DARKRED)
            label = name + (" (CONT.)" if cont else "")
            d.text((x + 6, y), label, font=F_SECT, fill=WHITE)
            y += BAR_H + BAR_GAP
            prev = name
        d, y = draw_story(img, d, s, x, y)
        # rule sits just under the source baseline (never strikes the
        # source text); a following photo or section bar covers it
        d.line([x, y + 1, x + COLW, y + 1], fill=RULE, width=1)
        y += extra
    return d, y


def fit_serif(d, text, maxw, start=54, floor=40):
    size = start
    while size > floor and d.textlength(text, font=font(SERIF_B, size)) > maxw:
        size -= 2
    return font(SERIF_B, size), size


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    n_stories = 1 + len(RAIL) + sum(len(s[1]) for s in SECTIONS)
    n_panels = 1 + len(RAIL) + sum(1 for sec in SECTIONS for s in sec[1] if s[3])
    print(f"stories={n_stories} panels={n_panels} sections={len(SECTIONS) + 1}")
    assert n_stories == 27 and n_panels == 13, (n_stories, n_panels)
    for story in RAIL + [s for sec in SECTIONS for s in sec[1]]:
        assert len(story[1].split()) <= 10, f"label over 10 words: {story[0]}"
        assert len(wrap(d, story[0], F_HEAD, COLW)) == 1, \
            f"headline not one line: {story[0]}"
        assert len(wrap(d, story[1], F_SUM, COLW)) == 1, \
            f"label wraps: {story[0]}"
        assert len(wrap(d, story[2], F_SRC, COLW)) == 1, \
            f"source wraps: {story[0]}"

    cols, col_h = plan_columns(d)
    print("column heights:", col_h)
    hero_img_h = HERO_IMG_H
    grid_top = MAST_H + 3 + hero_img_h + STAND_H + STAT_H
    rail_total = BAR_H + BAR_GAP + RAIL_H + 3
    avail = GRID_BOT - grid_top - rail_total
    print("hero image height:", hero_img_h, "grid avail:", avail)
    assert max(col_h) <= avail, f"grid too tall: {max(col_h)} > {avail}"

    # ---- masthead
    d.rectangle([0, 0, W, MAST_H], fill=INK)
    title = "THE WORLD IN ONE DAY"
    tw = d.textlength(title, font=F_MAST)
    d.text(((W - tw) / 2, 0), title, font=F_MAST, fill=WHITE)
    sub = "SATURDAY 5 DECEMBER 2026 · 27 SOURCED STORIES · ALL 6 CONTINENTS"
    sw = d.textlength(sub, font=F_MASTSUB)
    assert sw <= W - 30, f"masthead subline too wide: {sw}"
    d.text(((W - sw) / 2, 27), sub, font=F_MASTSUB, fill=(228, 228, 228))
    d.rectangle([0, MAST_H, W, MAST_H + 3], fill=RED)

    # ---- hero photo
    hy = MAST_H + 3
    img.paste(cover(scene("forthood"), W - 2 * MARGIN, hero_img_h, fy=0.25), (MARGIN, hy))
    d = ImageDraw.Draw(img)
    tag = "LEAD STORY · FORT HOOD, TEXAS"
    tagw = d.textlength(tag, font=F_SECT) + 16
    d.rectangle([MARGIN + 10, hy + 9, MARGIN + 10 + tagw, hy + 28], fill=RED)
    d.text((MARGIN + 18, hy + 11), tag, font=F_SECT, fill=WHITE)

    # ---- headline band (overlaid on the photo's foot)
    by = hy + hero_img_h - BAND_H
    d.rectangle([0, by, W, by + BAND_H], fill=INK)
    f_hl, hl_size = fit_serif(d, HERO_HEADLINE, W - 32)
    print("hero headline pt:", hl_size)
    hw = d.textlength(HERO_HEADLINE, font=f_hl)
    d.text(((W - hw) / 2, by + (BAND_H - hl_size) / 2 - 4), HERO_HEADLINE, font=f_hl, fill=WHITE)

    # ---- standfirst + source (source set beside the standfirst,
    # baseline-aligned, so the stat strip never covers it)
    sy = hy + hero_img_h + 3
    stand_lines = wrap(d, HERO_STAND, F_STAND, W - 2 * MARGIN)
    assert len(stand_lines) == 1, f"standfirst wraps: {stand_lines}"
    stand_w = d.textlength(stand_lines[0], font=F_STAND)
    src_w = d.textlength(HERO_SRC, font=F_HEROSRC)
    assert stand_w + 20 + src_w <= W - 2 * MARGIN, \
        f"standfirst + source too wide: {stand_w + src_w}"
    d.text((MARGIN, sy), stand_lines[0], font=F_STAND, fill=INK)
    d.text((W - MARGIN - src_w, sy + 3), HERO_SRC, font=F_HEROSRC, fill=RED)

    # ---- stat strip
    sty = hy + hero_img_h + STAND_H
    d.rectangle([0, sty, W, sty + STAT_H], fill=RED)
    stats = "   ·   ".join(HERO_STATS)
    stw = d.textlength(stats, font=F_STAT)
    assert stw <= W - 20, f"stat strip too wide: {stw}"
    d.text(((W - stw) / 2, sty + 3), stats, font=F_STAT, fill=WHITE)

    # ---- rail + grid
    gy = sty + STAT_H
    print("grid top:", gy, "grid bottom:", GRID_BOT)
    d, gy = draw_rail(img, d, gy)
    print("columns top:", gy)
    for i, col in enumerate(cols):
        x = MARGIN + i * (COLW + GUTTER)
        d, yend = draw_column(img, d, col, x, gy, GRID_BOT - gy)
        print(f"col {i} ends at {yend}")
        assert yend <= GRID_BOT + 2, f"col {i} overflow: {yend} > {GRID_BOT}"
        if i < NCOLS - 1:
            d.line([x + COLW + GUTTER // 2, gy, x + COLW + GUTTER // 2, GRID_BOT - 2],
                   fill=RULE, width=1)

    # ---- numbers strip + footer
    d.rectangle([0, GRID_BOT, W, GRID_BOT + NUM_H], fill=STRIPBG)
    d.line([0, GRID_BOT, W, GRID_BOT], fill=RED, width=2)
    nw = d.textlength(NUMBERS1, font=F_NUM)
    assert nw <= W - 16, f"numbers line too wide: {nw}"
    d.text(((W - nw) / 2, GRID_BOT + 2), NUMBERS1, font=F_NUM, fill=INK)
    d.rectangle([0, GRID_BOT + NUM_H, W, H], fill=INK)
    fw = d.textlength(FOOTER, font=F_FOOT)
    assert fw <= W - 16, f"footer too wide: {fw}"
    d.text(((W - fw) / 2, GRID_BOT + NUM_H + 3), FOOTER, font=F_FOOT, fill=WHITE)

    # ---- quantize to <= 1 MiB
    size = None
    for colors in (256, 224, 192, 160, 128, 96):
        q = img.quantize(colors=colors, method=Image.MEDIANCUT)
        q.save(OUT, optimize=True)
        size = os.path.getsize(OUT)
        print(f"colors={colors} bytes={size}")
        if size <= 1048576:
            break
    assert size is not None and size <= 1048576, f"output too large: {size}"
    os.chmod(OUT, 0o644)
    print("wrote", OUT, size)


if __name__ == "__main__":
    main()
