# The World in One Day — Saturday 5 December 2026

[![make.fun](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/Agusstyo/news-image-20261205-forthood/rank.svg)](https://make.fun/bounty/news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/Agusstyo/news-image-20261205-forthood/reward.svg)](https://make.fun/bounty/news-image-20261205)

Entry for the make.fun competition **news-image-20261205** ("Sum up 5 December's world news in one image").

![entry](entry.png)

## The front page (v7 — clean-anchor pass)

27 sourced stories from 4–5 December 2026 across all six continents, set as a newspaper front page built to stay readable at thumbnail size: six large anchor panels carry the page, every headline sits on a solid dark band in one line, and every label carries a single key figure in at most eight words.

- **Lead (scheduled tense):** the first US military execution since 1961 is set for Saturday — Nidal Hasan faces a firing squad at Fort Hood, Texas, at 13:00 CT after the Supreme Court denied his emergency stay on Friday; 13 killed in 2009, the first Army firing squad since 1945.
- **Top stories:** Kyiv under ballistic fire again (2 killed, 10 hurt); Bitcoin below $50,000 with Fear & Greed at a record low of 4; 6,000 US jobs lost against +90,000 expected, jobless rate 4.0%; a blast at Russia's Sarov nuclear centre kills 5; hostages seized at Barrick's Reko Diq copper mine in Balochistan (3–4 held, BLF claims 20+ — unconfirmed).
- **Europe:** blast at Russia's Sarov nuclear centre kills 5; Italy's general strike stops trains and the Rome metro; Ukraine talks move to Miami, with Dmitriev due Saturday and 38 lawmakers wanting Witkoff out.
- **Asia-Pacific:** Sara Duterte testifies at her impeachment trial; India's RBI surprises with a half-point hike to 6%; Yoon's drone sentence cut to 23 years; 15 dead from suspected bootleg liquor in Odisha.
- **Middle East:** a US F-16 goes down near Hormuz and its pilot is rescued by a drone boat; Gaza's tent cities declared disaster areas; Iran claims three more tankers mined in Hormuz (attributed, not independently confirmed; LNG carrier Glasgow hit 2 Dec); Beirut's "Friday of Popular Anger" rally sees a grenade injure soldiers; Netanyahu accepts a state inquiry into Oct 7.
- **Africa:** UAE accused of arming the RSF via Berbera; the Gambia votes with glass marbles — 1,146,474 voters dropping marbles into candidate drums; Congo Ebola at 12,254 cases with first vaccine doses; 52+ killed in Nigeria's Borgu reprisals.
- **Americas:** John Bolton sentenced to 6 months plus a $2.25M fine; Edmundo González comes home to Venezuela; US payrolls down 6,000 with unemployment at 4.0%; leaflets rain on Havana demanding free elections.
- **Oceania & sport:** Bougainville's statehood bid rejected 81–25; chess Game 9 drawn with Sindarov leading Gukesh 5–3 in Geneva; F1 qualifying Saturday in Abu Dhabi.

Every story carries its source and date on the page (Reko Diq: Reuters · 4 Dec; F-16: AP · 4 Dec; Gambia: IEC · 5 Dec — each verified in-session for v7). Figures are as reported by Reuters, AP, BLS, UKMTO, CoinGlass, FIDE and the other outlets named beside each story, with attributed claims kept attributed (the BLF hostage claim, the Pentagon's suspected missile, the IRGC tanker claim). The numbers strip along the foot sums the day up in words: 65 years since the last US military execution, 6,000 jobs lost, Fear at 4, 5 dead at Sarov, the 81–25 Bougainville vote, and 12,254 Ebola cases.

## How it is built (v7)

- `compose.py` renders `entry.png` (1024×1024) from generated scene images and the verified story slate: a Fort Hood hero in scheduled tense, a three-anchor rail (Kyiv / Bitcoin / Jobs), two large anchors (Sarov / Reko Diq), a three-panel photo row (Hormuz / Gaza / Chess), then 18 briefs in a 4×5 grid with a "Saturday watch" box, a numbers strip, and a date-audit footer. Every headline is one line on a solid dark band; labels carry one key figure in at most eight words; the jobs figure is written in words ("6,000 JOBS LOST") and unconfirmed claims stay attributed (BLF 20+ unconfirmed, Pentagon suspects missile, Iran's tanker claim unconfirmed). The page was checked at 300px wide: masthead, hero, every panel headline, and the numbers strip all read at thumbnail size.
- `main.py` is the entry program: standard-library only, it validates `entry.png` against the gate limits (PNG/JPEG magic, ≤1 MiB, ≤1024×1024 via PNG IHDR / JPEG SOF parsing) and copies it byte-for-byte to `$MAKEFUN_OUTPUT_DIR/entry.png` (default `/output`), verifying the written bytes hash-identical to the source.

Run it with:

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

---

Built for [make.fun](https://make.fun/bounty/news-image-20261205) · referral code `hh8nsv3m`
