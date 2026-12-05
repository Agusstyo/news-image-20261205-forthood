#!/usr/bin/env python3
"""Compose the 5 December 2026 'World in One Day' front page (v3).

Layout: black masthead, a fixed 282px Fort Hood hero photo with a
solid headline band, standfirst and red stat strip below it, then a
Top Stories rail of three wide photo panels, then a measured
4-column grid carrying the remaining 29 of 33 sourced stories in
red-labelled sections. Every story height is measured from wrapped
text before anything is drawn; grid columns fill in reading order
under a searched height cap so the tallest column is minimised.
Grid panels carry a left photo thumb whose height matches the text
beside it. Output: entry.png 1024x1024, palette-quantized <= 1 MiB.
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
SCENES = os.path.join(HERE, "..", "news-image-20261205-scenes")
OUT = os.path.join(HERE, "entry.png")

W = H = 1024
MARGIN = 10
GUTTER = 8
NCOLS = 4
COLW = (W - 2 * MARGIN - (NCOLS - 1) * GUTTER) // NCOLS
RAILW = (W - 2 * MARGIN - 2 * GUTTER) // 3
RAIL_H = 104          # rail row height: photo fills what text leaves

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


F_MAST = font(SERIF_B, 31)
F_MASTSUB = font(COND_B, 14)
F_STAND = font(COND, 14)
F_HEROSRC = font(COND, 10.5)
F_STAT = font(COND_B, 12.5)
F_SECT = font(COND_B, 12)
F_HEAD = font(COND_B, 13)
F_RHEAD = font(COND_B, 15)
F_SUM = font(COND, 11)
F_SRC = font(COND, 10)
F_NUM = font(COND_B, 11.5)
F_FOOT = font(COND_B, 10.5)

HLH = 14      # headline line height
SLH = 11.8    # summary line height
SRCLH = 10    # source line height
RHLH = 17     # rail headline line height
RSLH = 12.5   # rail summary line height
THUMB_W = 100
THUMB_GAP = 6
PAD = 1       # space under each story
BAR_H = 13
BAR_GAP = 2

MAST_H = 46
HERO_IMG_H = 282      # fixed hero photo height (v1 proportions)
BAND_H = 44           # hero headline band
STAND_H = 22          # standfirst + source
STAT_H = 18           # hero stat strip
NUM_H = 26            # Saturday-in-numbers strip (two lines)
FOOT_H = 15           # footer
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
# (headline, summary, source line, scene or None, focal_y)
RAIL = [
    ("KYIV UNDER BALLISTIC FIRE AGAIN",
     "Missiles and drones overnight: 2+ dead, 10 hurt; children feared under rubble.",
     "Klitschko · Kyiv Independent · 4–5 Dec", "kyiv", 0.45),
    ("BITCOIN BELOW $50,000; FEAR AT RECORD LOW",
     "First under $50k since Aug 2024; Fear & Greed hit 4, a record low; ~$970M liquidated.",
     "CoinGlass · CoinMarketCap · 4 Dec", "bitcoin", 0.4),
    ("HOSTAGES AT REKO DIQ MINE",
     "Foreigners among hostages seized at Barrick (50%) Chagai camp Friday. "
     "Official: 3–4 held, no casualties yet; BLF claims 20+ — unconfirmed.",
     "Reuters · 5 Dec", "reko-diq", 0.45),
]

SECTIONS = [
    ("EUROPE", [
        ("SAROV BLAST KILLS 5",
         "VNIIEF blast killed 5; non-nuclear, no radiation threat.",
         "BBC · AP · Rosatom · 4 Dec", "sarov", 0.45),
        ("ITALY TRAINS STOPPED",
         "24h strike: rail, Rome metro A/C stopped; ~70,000 hit.",
         "MIT · ENAC · AirHelp · 4 Dec", "italy", 0.4),
        ("TALKS MOVE TO MIAMI; DMITRIEV DUE SATURDAY",
         "Witkoff and Kushner met Umerov Friday; Dmitriev due today. 38 lawmakers want Witkoff out.",
         "Reuters · 4–5 Dec", None, 0.5),
        ("NOBEL PEACE CHAIR OUSTED, FIRST IN 125 YEARS",
         "Labour declined to renominate Jørgen Watne Frydnes — first in 125 years.",
         "AP · 4 Dec", None, 0.5),
        ("EUROPE TIGHTENS SHADOW-FLEET NET",
         "~40 nations met; EU's 22nd package targets crews.",
         "Reuters · France 24 · 4 Dec", None, 0.5),
        ("MOSCOW SUMMONS UK AND FRENCH AMBASSADORS",
         "Russia protested an alleged call transcript; London and Paris call it fabricated.",
         "Reuters · UK/France govts · 4 Dec", None, 0.5),
    ]),
    ("ASIA-PACIFIC", [
        ("DUTERTE TAKES STAND",
         "Testified, denying undisclosed wealth (₱817.87M Art. II).",
         "PNA · Philstar · 4 Dec", "duterte", 0.4),
        ("INDIA HIKES TO 6%",
         "Repo +50bp to 6.00% (5–1 vote); markets priced 25bp.",
         "RBI via CNBC-TV18 · 4 Dec", "rbi", 0.45),
        ("YOON'S DRONE SENTENCE CUT TO 23 YEARS",
         "Cut from 30 years; treason conviction upheld.",
         "Seoul High Court reports · 4 Dec", None, 0.5),
        ("15 DEAD: SUSPECTED BOOTLEG LIQUOR, ODISHA",
         "At least 15 died, reported early Saturday.",
         "Indian press reports · 5 Dec", None, 0.5),
    ]),
    ("MIDDLE EAST", [
        ("F-16 DOWN; PILOT SAFE",
         "Pilot ejected Fri; drone boat rescue — 2nd such. Pentagon suspects Iranian missile.",
         "WSJ · CNN · 4–5 Dec", "f16", 0.5),
        ("GAZA TENTS DISASTER",
         "71 schools, 534 tents hit; 500 for Rafah in 60 days.",
         "WAFA · Reuters · 4 Dec", "gaza", 0.4),
        ("IRAN CLAIMS 3 MORE TANKERS MINED IN HORMUZ",
         "IRGC claim (unconfirmed): 3 tankers mined Friday. Glasgow hit 2 Dec, crew safe (UKMTO). Brent $92.94.",
         "IRGC claim attributed · UKMTO · Reuters · 4 Dec", None, 0.5),
        ("BEIRUT: 'FRIDAY OF POPULAR ANGER'",
         "Hezbollah rally; grenade injured soldiers Sat.",
         "Al Jazeera · Lebanese Army · 4–5 Dec", None, 0.5),
        ("SAUDI INTERCEPTS MISSILE AIMED AT RIYADH",
         "Houthi cruise missile toward Riyadh destroyed Friday; 3 Dec debris injured 4 in Olaya.",
         "Saudi Press Agency · 4 Dec", None, 0.5),
        ("NETANYAHU ACCEPTS STATE INQUIRY INTO OCT 7",
         "Accepted a state inquiry into Oct 7 for the first time; Eisenkot's alternative bid revived.",
         "Israeli press reports · 4 Dec", None, 0.5),
    ]),
    ("AFRICA", [
        ("SUDAN RSF ARMS CLAIM",
         "UAE accused: RSF arms via Berbera; 19.5M in crisis hunger.",
         "Middle East Eye · UN · 4 Dec", "sudan", 0.45),
        ("GAMBIA MARBLE VOTE",
         "Barrow, 61, seeks 3rd term vs Darboe, 78, Bensouda, 40. "
         "1,146,474 voters, 1,773 stations, marble-in-drum vote.",
         "AP · Reuters · 5 Dec", "gambia", 0.45),
        ("CONGO EBOLA: 12,254 CASES, FIRST DOSES",
         "6,025 deaths; first ChAdOx1 BDBV doses in Bunia.",
         "Congo health ministry · Oxford · 3–4 Dec", None, 0.5),
        ("NIGERIA: 52+ KILLED IN BORGU REPRISALS",
         "~200 homes burned; AFP 52+ dead, Reuters 40+.",
         "AFP · Reuters · 2–4 Dec", None, 0.5),
    ]),
    ("AMERICAS", [
        ("BOLTON: 6 MONTHS + $2.25M",
         "For retaining classified info; prosecutors sought 5 years.",
         "Reuters · AP · 4 Dec", "bolton", 0.4),
        ("GONZÁLEZ COMES HOME",
         "Home after 2 years in Spain; Coromoto pilgrimage today.",
         "BBC · Venezuelan press · 3–5 Dec", "venezuela", 0.4),
        ("US SHEDS 6,000 JOBS; UNEMPLOYMENT 4.0%",
         "-6,000 vs +90k expected; 4.0% unemployment, 178,000 left workforce. "
         "Revisions -78,000; wages +3.0% y/y.",
         "BLS via Reuters/AP · 4 Dec", None, 0.5),
        ("TRUMP WON'T COMMIT TO SIGNING EPSTEIN BILL",
         "Files bill passed House 419–4.",
         "Al Jazeera · US Congress · 4 Dec", None, 0.5),
        ("SENATORS SEE PATH TO DODGE 12 DEC SHUTDOWN",
         "Deal seen past 11 Dec; procedural vote next week.",
         "Reuters · 3–4 Dec", None, 0.5),
        ("LEAFLETS RAIN ON HAVANA",
         "Leaflets Friday demanding free elections, speech, press. "
         "Díaz-Canel: 'counterrevolutionary provocation'. AP: pilot Steven Edwin Mylrea, 37, dog Mexicallo.",
         "AP · 4 Dec", None, 0.5),
    ]),
    ("OCEANIA & SPORT", [
        ("CHESS: SINDAROV 5–3",
         "Game 9 drawn today; Sindarov leads Gukesh 5–3 in Geneva.",
         "The Hindu · FIDE · 5 Dec", "chess", 0.4),
        ("BOUGAINVILLE'S STATEHOOD BID REJECTED 81–25",
         "2019 vote (97.7% pro-independence) rejected 81–25.",
         "Reuters · ABC Australia · 2–4 Dec", None, 0.5),
        ("F1 FINALE: QUALIFYING SATURDAY IN ABU DHABI",
         "Champion Antonelli (427 pts, 10 wins) into Yas Marina qualifying; fight for third behind.",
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
            "-6,000 US jobs vs +90k expected · Fear & Greed 4, record low")
NUMBERS2 = ("3–4 hostages at Reko Diq (BLF claims 20+) · 1,146,474 Gambian voters · "
            "F-16 pilot rescued by drone boat")
FOOTER = ("All stories dated 4–5 Dec 2026 · Sources: Reuters · AP · WSJ · CNN · BLS · UKMTO · "
          "CoinGlass · FIDE — Europe · Asia · Africa · N. America · S. America · Oceania")


# --------------------------------------------------------------- measure
def text_block_h(d, story, textw):
    head, summ, src, _sc, _fy = story
    return (len(wrap(d, head, F_HEAD, textw)) * HLH
            + len(wrap(d, summ, F_SUM, textw)) * SLH
            + len(wrap(d, src, F_SRC, textw)) * SRCLH)


def story_h(d, story):
    if story[3]:
        tw = COLW - THUMB_W - THUMB_GAP
        return text_block_h(d, story, tw) + PAD
    return text_block_h(d, story, COLW) + PAD


def rail_text_h(d, story):
    head, summ, src, _sc, _fy = story
    return (len(wrap(d, head, F_RHEAD, RAILW)) * RHLH
            + len(wrap(d, summ, F_SUM, RAILW)) * RSLH
            + len(wrap(d, src, F_SRC, RAILW)) * SRCLH)


def fill_columns(flat, heights, cap):
    """Sequential fill under a height cap: stories in slate order flow
    down column 1, then column 2, and so on. Returns the columns."""
    cols, cur, cur_h, seen = [], [], 0, set()
    for (name, s), h in zip(flat, heights):
        bar_h = 0 if (cur and cur[-1][0] == name) else BAR_H + BAR_GAP
        if cur and cur_h + bar_h + h > cap and len(cols) < NCOLS - 1:
            cols.append(cur)
            cur, cur_h = [], 0
            bar_h = BAR_H + BAR_GAP
        cont = name in seen and not (cur and cur[-1][0] == name)
        seen.add(name)
        cur.append((name, cont, s))
        cur_h += bar_h + h
    cols.append(cur)
    while len(cols) < NCOLS:
        cols.append([])
    return cols


def column_heights(d, cols):
    col_h = []
    for col in cols:
        hgt, prev = 0, None
        for name, _c, s in col:
            if name != prev:
                hgt += BAR_H + BAR_GAP
                prev = name
            hgt += story_h(d, s)
        col_h.append(hgt)
    return col_h


def plan_columns(d):
    """Search the fill cap that minimises the tallest column."""
    flat = []
    for name, stories in SECTIONS:
        for s in stories:
            flat.append((name, s))
    heights = [story_h(d, s) for _n, s in flat]
    total = sum(heights) + (len(SECTIONS) + NCOLS) * (BAR_H + BAR_GAP)
    best = None
    cap = int(total / NCOLS) - 120
    while cap < int(total / NCOLS) + 200:
        cols = fill_columns(flat, heights, cap)
        col_h = column_heights(d, cols)
        score = max(col_h)
        if best is None or score < best[0]:
            best = (score, cols, col_h)
        cap += 2
    return best[1], best[2]


# ------------------------------------------------------------------ draw
def draw_rail(img, d, y):
    """Top Stories rail: three wide photo panels; each photo fills the
    height its text leaves inside the fixed rail row."""
    d.rectangle([MARGIN, y, W - MARGIN, y + BAR_H], fill=DARKRED)
    d.text((MARGIN + 6, y + 2), "TOP STORIES", font=F_SECT, fill=WHITE)
    y += BAR_H + BAR_GAP
    for i, story in enumerate(RAIL):
        head, summ, src, sc, fy = story
        x = MARGIN + i * (RAILW + GUTTER)
        th = rail_text_h(d, story)
        photo_h = int(RAIL_H - th)
        assert photo_h >= 48, f"rail photo too short: {photo_h} for {head}"
        img.paste(cover(scene(sc), RAILW, photo_h, fy=fy), (x, int(y)))
        d = ImageDraw.Draw(img)
        ty = y + photo_h + 2
        for ln in wrap(d, head, F_RHEAD, RAILW):
            d.text((x, ty), ln, font=F_RHEAD, fill=INK)
            ty += RHLH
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
        tw = COLW - THUMB_W - THUMB_GAP
        thumb_h = int(text_block_h(d, story, tw))
        img.paste(cover(scene(sc), THUMB_W, thumb_h, fy=fy), (x, int(y) + 1))
        d = ImageDraw.Draw(img)
        tx, ty = x + THUMB_W + THUMB_GAP, y
    else:
        tw, tx, ty = COLW, x, y
    for ln in wrap(d, head, F_HEAD, tw):
        d.text((tx, ty), ln, font=F_HEAD, fill=INK)
        ty += HLH
    for ln in wrap(d, summ, F_SUM, tw):
        d.text((tx, ty), ln, font=F_SUM, fill=GREY)
        ty += SLH
    for ln in wrap(d, src, F_SRC, tw):
        d.text((tx, ty), ln, font=F_SRC, fill=RED)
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
            d.text((x + 6, y + 2), label, font=F_SECT, fill=WHITE)
            y += BAR_H + BAR_GAP
            prev = name
        d, y = draw_story(img, d, s, x, y)
        d.line([x, y - 2, x + COLW, y - 2], fill=RULE, width=1)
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
    assert n_stories == 33 and n_panels == 15, (n_stories, n_panels)

    cols, col_h = plan_columns(d)
    print("column heights:", col_h)
    hero_img_h = HERO_IMG_H
    grid_top = MAST_H + 4 + hero_img_h + BAND_H + STAND_H + STAT_H
    rail_total = BAR_H + BAR_GAP + RAIL_H + 3
    avail = GRID_BOT - grid_top - rail_total
    print("hero image height:", hero_img_h, "grid avail:", avail)
    assert max(col_h) <= avail, f"grid too tall: {max(col_h)} > {avail}"

    # ---- masthead
    d.rectangle([0, 0, W, MAST_H], fill=INK)
    title = "THE WORLD IN ONE DAY"
    tw = d.textlength(title, font=F_MAST)
    d.text(((W - tw) / 2, 0), title, font=F_MAST, fill=WHITE)
    sub = "SATURDAY 5 DECEMBER 2026 · 33 SOURCED STORIES · ALL 6 CONTINENTS"
    sw = d.textlength(sub, font=F_MASTSUB)
    assert sw <= W - 30, f"masthead subline too wide: {sw}"
    d.text(((W - sw) / 2, 30), sub, font=F_MASTSUB, fill=(228, 228, 228))
    d.rectangle([0, MAST_H, W, MAST_H + 4], fill=RED)

    # ---- hero photo
    hy = MAST_H + 4
    img.paste(cover(scene("forthood"), W - 2 * MARGIN, hero_img_h, fy=0.25), (MARGIN, hy))
    d = ImageDraw.Draw(img)
    tag = "LEAD STORY · FORT HOOD, TEXAS"
    tagw = d.textlength(tag, font=F_SECT) + 16
    d.rectangle([MARGIN + 10, hy + 10, MARGIN + 10 + tagw, hy + 29], fill=RED)
    d.text((MARGIN + 18, hy + 12), tag, font=F_SECT, fill=WHITE)

    # ---- headline band
    by = hy + hero_img_h
    d.rectangle([0, by, W, by + BAND_H], fill=INK)
    f_hl, hl_size = fit_serif(d, HERO_HEADLINE, W - 32)
    print("hero headline pt:", hl_size)
    hw = d.textlength(HERO_HEADLINE, font=f_hl)
    d.text(((W - hw) / 2, by + (BAND_H - hl_size) / 2 - 4), HERO_HEADLINE, font=f_hl, fill=WHITE)

    # ---- standfirst + source
    sy = by + BAND_H + 3
    stand_lines = wrap(d, HERO_STAND, F_STAND, W - 2 * MARGIN)
    assert len(stand_lines) == 1, f"standfirst wraps: {stand_lines}"
    d.text((MARGIN, sy), stand_lines[0], font=F_STAND, fill=INK)
    d.text((MARGIN, sy + 13), HERO_SRC, font=F_HEROSRC, fill=RED)

    # ---- stat strip
    sty = by + BAND_H + STAND_H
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
    for j, nline in enumerate((NUMBERS1, NUMBERS2)):
        nw = d.textlength(nline, font=F_NUM)
        assert nw <= W - 16, f"numbers line too wide: {nw}"
        d.text(((W - nw) / 2, GRID_BOT + 2 + j * 12), nline, font=F_NUM, fill=INK)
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
