# The World in One Day — Saturday 5 December 2026

[![make.fun](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/Agusstyo/news-image-20261205-forthood/rank.svg)](https://make.fun/bounty/news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/Agusstyo/news-image-20261205-forthood/reward.svg)](https://make.fun/bounty/news-image-20261205)

Entry for the make.fun competition **news-image-20261205** ("Sum up 5 December's world news in one image").

![entry](entry.png)

## The front page

27 sourced stories from 4–5 December 2026 across all six continents, set as a newspaper front page:

- **Lead:** the first US military execution since 1961 — Nidal Hasan faces a firing squad at Fort Hood, Texas, after the Supreme Court denied his emergency stay.
- **Top stories:** Kyiv under ballistic fire again; Bitcoin below $50,000 with Fear & Greed at a record low of 4; hostages seized at Barrick's Reko Diq copper mine in Balochistan (3–4 held, BLF claims 20+ — unconfirmed).
- **Europe:** blast at Russia's Sarov nuclear centre kills 5; Italy's general strike stops trains and the Rome metro; Ukraine talks move to Miami, with Dmitriev due Saturday and 38 lawmakers wanting Witkoff out.
- **Asia-Pacific:** Sara Duterte testifies at her impeachment trial; India's RBI surprises with a half-point hike to 6%; Yoon's drone sentence cut to 23 years; 15 dead from suspected bootleg liquor in Odisha.
- **Middle East:** a US F-16 goes down near Hormuz and its pilot is rescued by a drone boat; Gaza's tent cities declared disaster areas; Iran claims three more tankers mined in Hormuz (attributed, not independently confirmed; LNG carrier Glasgow hit 2 Dec); Beirut's "Friday of Popular Anger" rally sees a grenade injure soldiers; Netanyahu accepts a state inquiry into Oct 7.
- **Africa:** UAE accused of arming the RSF via Berbera; the Gambia votes with glass marbles — 1,146,474 voters dropping marbles into candidate drums; Congo Ebola at 12,254 cases with first vaccine doses; 52+ killed in Nigeria's Borgu reprisals.
- **Americas:** John Bolton sentenced to 6 months plus a $2.25M fine; Edmundo González comes home to Venezuela; US payrolls down 6,000 with unemployment at 4.0%; leaflets rain on Havana demanding free elections.
- **Oceania & sport:** Bougainville's statehood bid rejected 81–25; chess Game 9 drawn with Sindarov leading Gukesh 5–3 in Geneva; F1 qualifying Saturday in Abu Dhabi.

Every story carries its source and date on the page. Figures are as reported by Reuters, AP, WSJ, CNN, BLS, UKMTO, CoinGlass, FIDE and the other outlets named beside each story, with attributed claims kept attributed (the BLF hostage claim, the Pentagon's suspected missile, the IRGC tanker claim). A "Saturday in numbers" strip along the foot sums the day up: 65 years since the last US military execution, −6,000 US jobs against +90k expected, Fear & Greed at 4, 3–4 hostages at Reko Diq (BLF claims 20+), 1,146,474 Gambian voters, and an F-16 pilot rescued by drone boat.

## How it is built

- `compose.py` renders `entry.png` (1024×1024) from generated scene images and the story slate: a 248px Fort Hood hero, a three-panel Top Stories rail, and a measured three-column grid that always fits. Photo panels carry their headline on a solid band over the photo foot, and every story is told in a short label of at most ten words carrying its key figure — 13 photo panels in all, set to stay legible at small sizes.
- `main.py` is the entry program: standard-library only, it validates `entry.png` against the gate limits (PNG/JPEG, ≤1 MiB, ≤1024×1024) and copies it to `$MAKEFUN_OUTPUT_DIR/entry.png` (default `/output`), verifying the bytes are identical.

Run it with:

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

---

Built for [make.fun](https://make.fun/bounty/news-image-20261205) · referral code `hh8nsv3m`
