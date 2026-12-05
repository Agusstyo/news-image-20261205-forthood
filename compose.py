#!/usr/bin/env python3
"""Compose the 5 December 2026 'World in One Day' front page.

Layout: black masthead, Fort Hood hero band (photo, solid headline
band, standfirst, red stat strip), then a measured 3-column grid of
35 sourced stories in 7 red-labelled sections. Columns fill in
reading order (down column 1, then column 2 ...); every story height
is measured from wrapped text before anything is drawn, and the hero
photo height absorbs the remaining slack so the grid always fits.
Panels carry a left photo thumb whose height adapts to the text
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
NCOLS = 3
COLW = (W - 2 * MARGIN - (NCOLS - 1) * GUTTER) // NCOLS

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


F_MAST = font(SERIF_B, 35)
F_MASTSUB = font(COND_B, 17)
F_STAND = font(COND, 15)
F_HEROSRC = font(COND, 11)
F_STAT = font(COND_B, 13)
F_SECT = font(COND_B, 13)
F_HEAD = font(COND_B, 13.5)
F_SUM = font(COND, 10.25)
F_SRC = font(COND, 9.25)
F_NUM = font(COND_B, 10.25)
F_FOOT = font(COND_B, 11)

HLH = 13.5    # headline line height
SLH = 10.5    # summary line height
SRCLH = 9.5   # source line height
THUMB_W = 124
THUMB_GAP = 7
THUMB_MIN_H = 56
THUMB_MAX_H = 100
PAD = 2       # space under each story
BAR_H = 15
BAR_GAP = 2

MAST_H = 52
BAND_H = 50           # hero headline band
STAND_H = 32          # standfirst + source
STAT_H = 18           # hero stat strip
NUM_H = 22            # Saturday-in-numbers strip
FOOT_H = 20           # footer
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
SECTIONS = [
    ("TOP STORIES", [
        ("KYIV UNDER BALLISTIC FIRE AGAIN",
         "Missiles and drones overnight: 2+ dead, 10 hurt; children feared under rubble.",
         "Klitschko · Kyiv Independent · 4–5 Dec", "kyiv", 0.45),
        ("BITCOIN BELOW $50,000; FEAR AT RECORD LOW",
         "First under $50k since Aug 2024; Fear & Greed hit 4, a record low; ~$970M liquidated.",
         "CoinGlass · CoinMarketCap · 4 Dec", "bitcoin", 0.4),
        ("HOSTAGES AT REKO DIQ MINE",
         "Militants attacked Barrick's Reko Diq copper camp in Chagai Friday, seizing hostages incl. foreigners. "
         "Official: 3–4 held, no casualties yet; BLF claims 20+ — unconfirmed. Bugti confirmed Saturday; "
         "operation under way. Barrick (50% owner) confirmed, review to mid-2027.",
         "Reuters · 5 Dec", "reko-diq", 0.45),
    ]),
    ("EUROPE", [
        ("BLAST AT RUSSIA'S NUCLEAR CENTRE KILLS 5",
         "Explosion at VNIIEF killed 5 staff; non-nuclear site, no radiation threat, officials say.",
         "BBC · AP · Rosatom · 4 Dec", "sarov", 0.45),
        ("ITALY STRIKES: TRAINS STOP, ROME METRO HALTED",
         "24-hour general strike stopped rail and Rome metro A/C; ~70,000 air passengers hit.",
         "MIT · ENAC · AirHelp · 4 Dec", "italy", 0.4),
        ("TALKS MOVE TO MIAMI; DMITRIEV DUE SATURDAY",
         "Witkoff and Kushner met Umerov Friday; Dmitriev due today. 38 lawmakers want Witkoff out.",
         "Reuters · 4–5 Dec", None, 0.5),
        ("NOBEL PEACE CHAIR OUSTED, FIRST IN 125 YEARS",
         "Labour declined to renominate chair Jørgen Watne Frydnes — a first in 125 years.",
         "AP · 4 Dec", None, 0.5),
        ("EUROPE TIGHTENS NET ON RUSSIA'S SHADOW FLEET",
         "France and UK convened ~40 countries; EU's 22nd sanctions package targets tanker crews.",
         "Reuters · France 24 · 4 Dec", None, 0.5),
        ("MOSCOW SUMMONS UK AND FRENCH AMBASSADORS",
         "Russia protested an alleged call transcript; London and Paris call it fabricated.",
         "Reuters · UK/France govts · 4 Dec", None, 0.5),
    ]),
    ("ASIA-PACIFIC", [
        ("DUTERTE TAKES THE STAND",
         "Sara Duterte testified for the first time, denying undisclosed wealth (₱817.87M Article II).",
         "PNA · Philstar · 4 Dec", "duterte", 0.4),
        ("INDIA SURPRISES WITH HALF-POINT HIKE TO 6%",
         "Repo rate raised 50bp to 6.00% (5–1 vote) — more than the 25bp markets priced in.",
         "RBI via CNBC-TV18 · 4 Dec", "rbi", 0.45),
        ("KOSPI WHIPSAWS AFTER 20% SURGE",
         "Surged ~20% in seven sessions to 5,518.27, then tumbled; still ~40% below June's peak.",
         "Korea Exchange · JoongAng Daily · 3–4 Dec", None, 0.5),
        ("YOON'S DRONE SENTENCE CUT TO 23 YEARS",
         "High Court cut his sentence from 30 years, upholding the general-treason conviction.",
         "Seoul High Court reports · 4 Dec", None, 0.5),
        ("TAIWAN CONFIRMS VOTE; NUCLEAR REFERENDUM PASSES",
         "22 local winners confirmed; nuclear referendum passed 7,434,677 to 4,557,768.",
         "Taiwan CEC · 4 Dec", None, 0.5),
        ("15 DEAD FROM SUSPECTED BOOTLEG LIQUOR IN ODISHA",
         "At least 15 died from alleged counterfeit liquor, reported early Saturday.",
         "Indian press reports · 5 Dec", None, 0.5),
    ]),
    ("MIDDLE EAST", [
        ("US F-16 DOWN NEAR HORMUZ; PILOT RESCUED",
         "F-16 on routine patrol went down Friday; pilot ejected, picked up by a Saronic Corsair drone boat, "
         "then a USAF rescue team — second drone-boat rescue. Pentagon suspects Iranian missile (WaPo); "
         "Trump: pilot 'in great shape', cause unknown.",
         "WSJ · CNN · 4–5 Dec", "f16", 0.5),
        ("GAZA'S TENT CITIES DECLARED DISASTER AREAS",
         "Storms damaged 71 schools, 534 education tents; 500 peacekeepers due in Rafah in 60 days.",
         "WAFA · Reuters · 4 Dec", "gaza", 0.4),
        ("IRAN CLAIMS 3 MORE TANKERS MINED IN HORMUZ",
         "IRGC claim: 3 tankers struck naval mines in Hormuz Friday — attributed, not independently confirmed. "
         "Verified: LNG carrier Glasgow hit by unknown projectile 2 Dec, crew safe (UKMTO). Brent $92.94 (3 Dec close).",
         "IRGC claim attributed · UKMTO · Reuters · 4 Dec", None, 0.5),
        ("BEIRUT: 'FRIDAY OF POPULAR ANGER'",
         "Hezbollah rally against case referral; grenade attack injured soldiers early Saturday.",
         "Al Jazeera · Lebanese Army · 4–5 Dec", None, 0.5),
        ("SAUDI INTERCEPTS CRUISE MISSILE AIMED AT RIYADH",
         "Houthi cruise missile toward Riyadh destroyed Friday; 3 Dec debris injured 4 in Olaya.",
         "Saudi Press Agency · 4 Dec", None, 0.5),
        ("NETANYAHU ACCEPTS STATE INQUIRY INTO OCT 7",
         "Accepted a state inquiry into Oct 7 for the first time; Eisenkot's alternative bid revived.",
         "Israeli press reports · 4 Dec", None, 0.5),
    ]),
    ("AFRICA", [
        ("SUDAN: UAE ACCUSED OF ARMING RSF VIA BERBERA",
         "UAE accused of supplying RSF via Berbera port; 19.5M Sudanese face crisis hunger — UN.",
         "Middle East Eye · UN · 4 Dec", "sudan", 0.45),
        ("GAMBIA VOTES WITH MARBLES",
         "President Barrow, 61, seeks a third five-year term (1997 constitution: no term limits) "
         "vs Darboe, 78, Bensouda, 40 + four others. "
         "1,146,474 voters at 1,773 stations, 08:00–17:00 GMT: each drops a glass marble into a sealed drum, "
         "striking a bell. No runoff; results ~a day after close.",
         "AP · Reuters · 5 Dec", "gambia", 0.45),
        ("CONGO EBOLA: 12,254 CASES; FIRST VACCINE DOSES",
         "12,254 cases, 6,025 deaths; first ChAdOx1 BDBV vaccine doses given in Bunia.",
         "Congo health ministry · Oxford · 3–4 Dec", None, 0.5),
        ("NIGERIA: 52+ KILLED IN BORGU REPRISALS",
         "~200 homes burned in Borgu; AFP intelligence report: 52+ dead; Reuters sources: 40+.",
         "AFP · Reuters · 2–4 Dec", None, 0.5),
    ]),
    ("AMERICAS", [
        ("BOLTON GETS 6 MONTHS + $2.25M FINE",
         "Sentenced for retaining classified information; prosecutors had sought 5 years.",
         "Reuters · AP · 4 Dec", "bolton", 0.4),
        ("GONZÁLEZ COMES HOME; PILGRIMAGE SATURDAY",
         "Returned to Caracas after two years' exile in Spain; Coromoto pilgrimage today.",
         "BBC · Venezuelan press · 3–5 Dec", "venezuela", 0.4),
        ("US SHEDS 6,000 JOBS; UNEMPLOYMENT 4.0%",
         "Payrolls −6,000 vs +90k expected; unemployment 4.0%, lowest since Jan 2025, as 178,000 left the workforce. "
         "Sep+Oct revised down 78,000; wages +3.0% y/y, slowest in ~6 years.",
         "BLS via Reuters/AP · 4 Dec", None, 0.5),
        ("TRUMP WON'T COMMIT TO SIGNING EPSTEIN BILL",
         "Files bill passed House 419–4; Trump: it 'has nothing to do with me'.",
         "Al Jazeera · US Congress · 4 Dec", None, 0.5),
        ("SENATORS SEE PATH TO DODGE 12 DEC SHUTDOWN",
         "Bipartisan deal seen to fund government past 11 Dec; procedural vote next week.",
         "Reuters · 3–4 Dec", None, 0.5),
        ("LEAFLETS RAIN ON HAVANA",
         "Plane dropped leaflets Friday demanding free elections, free speech, free press; "
         "Díaz-Canel: 'counterrevolutionary provocation'. AP: pilot Canadian Steven Edwin Mylrea, 37, "
         "with dog Mexicallo, landed in Florida Keys. Leaflets titled 'The Declaration of Independence "
         "of the Cuban People': 'No party owns Cuba. No leader owns Cuba.' "
         "Cellphone + clothes packages dropped too.",
         "AP · 4 Dec", None, 0.5),
    ]),
    ("OCEANIA & SPORT", [
        ("CHESS: GAME 9 DRAWN; SINDAROV HOLDS LEAD",
         "Game 9 drawn early today; Sindarov leads Gukesh 5–3 in the Geneva title match.",
         "The Hindu · FIDE · 5 Dec", "chess", 0.4),
        ("BOUGAINVILLE'S STATEHOOD BID REJECTED 81–25",
         "Parliament rejected ratifying the 2019 referendum (97.7% for independence), 81–25.",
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
              "FIRST ARMY FIRING SQUAD SINCE 1945", "13:00 CT TODAY · FORT HOOD, TEXAS"]
NUMBERS = ("SATURDAY IN NUMBERS — 65 years since last US military execution · "
           "−6,000 US jobs vs +90k expected · Fear & Greed 4, record low · "
           "3–4 hostages at Reko Diq (BLF claims 20+) · 1,146,474 Gambian voters · "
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
        th = text_block_h(d, story, tw)
        thumb_h = min(max(THUMB_MIN_H, th), THUMB_MAX_H)
        return max(thumb_h, th) + PAD
    return text_block_h(d, story, COLW) + PAD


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
        cap += 4
    return best[1], best[2]


# ------------------------------------------------------------------ draw
def draw_story(img, d, story, x, y):
    head, summ, src, sc, fy = story
    if sc:
        tw = COLW - THUMB_W - THUMB_GAP
        th = text_block_h(d, story, tw)
        thumb_h = int(min(max(THUMB_MIN_H, th), THUMB_MAX_H))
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

    n_stories = 1 + sum(len(s[1]) for s in SECTIONS)
    n_panels = 1 + sum(1 for sec in SECTIONS for s in sec[1] if s[3])
    print(f"stories={n_stories} panels={n_panels} sections={len(SECTIONS)}")
    assert n_stories == 35 and n_panels == 15, (n_stories, n_panels)

    cols, col_h = plan_columns(d)
    grid_h = max(col_h)
    print("column heights:", col_h)
    hero_img_h = int(GRID_BOT - grid_h - (MAST_H + 4 + BAND_H + STAND_H + STAT_H))
    print("hero image height:", hero_img_h)
    assert hero_img_h >= 110, f"grid too tall: {grid_h}, hero would be {hero_img_h}"

    # ---- masthead
    d.rectangle([0, 0, W, MAST_H], fill=INK)
    title = "THE WORLD IN ONE DAY"
    tw = d.textlength(title, font=F_MAST)
    d.text(((W - tw) / 2, 0), title, font=F_MAST, fill=WHITE)
    sub = "SATURDAY 5 DECEMBER 2026 · 35 SOURCED STORIES · ALL 6 CONTINENTS"
    sw = d.textlength(sub, font=F_MASTSUB)
    assert sw <= W - 30, f"masthead subline too wide: {sw}"
    d.text(((W - sw) / 2, 35), sub, font=F_MASTSUB, fill=(228, 228, 228))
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
    d.text((MARGIN, sy + 16), HERO_SRC, font=F_HEROSRC, fill=RED)

    # ---- stat strip
    sty = by + BAND_H + STAND_H
    d.rectangle([0, sty, W, sty + STAT_H], fill=RED)
    stats = "   ·   ".join(HERO_STATS)
    stw = d.textlength(stats, font=F_STAT)
    assert stw <= W - 20, f"stat strip too wide: {stw}"
    d.text(((W - stw) / 2, sty + 4), stats, font=F_STAT, fill=WHITE)

    # ---- grid
    gy = sty + STAT_H
    print("grid top:", gy, "grid bottom:", GRID_BOT)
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
    nw = d.textlength(NUMBERS, font=F_NUM)
    assert nw <= W - 16, f"numbers strip too wide: {nw}"
    d.text(((W - nw) / 2, GRID_BOT + 5), NUMBERS, font=F_NUM, fill=INK)
    d.rectangle([0, GRID_BOT + NUM_H, W, H], fill=INK)
    fw = d.textlength(FOOTER, font=F_FOOT)
    assert fw <= W - 16, f"footer too wide: {fw}"
    d.text(((W - fw) / 2, GRID_BOT + NUM_H + 5), FOOTER, font=F_FOOT, fill=WHITE)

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
