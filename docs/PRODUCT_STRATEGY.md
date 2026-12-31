# Product Strategy — Making Second Press Actually Available

This document turns the big Second Press 2.0 vision into a launch plan a solo builder can afford, test honestly, and ship without stalling in certification or tooling debt.

---

## 1. The Core Problem

Juicer pulp, nut-milk okara, smoothie pulp, and spent grain are usually thrown out even though they were clean, edible ingredients minutes earlier. Concept 0.1 nailed the **hard truths**:

- Collection must start **at the source** (mixed bin waste stays out forever).
- Drying removes water, not pathogens or heat-stable toxins.
- A dry surface cannot prove a safe center.
- Every batch needs tracking, wet/dry isolation, and fail-closed fault handling.

Concept 0.1's bottleneck is **ergonomics and reach**: three separate stations, four manual transfers, carrot pulp only, and a manual frame that still asks the user to scoop, pull, lift carefully, and hand-press.

---

## 2. Three-Stage Launch Architecture

Shipping the full countertop tower first forces you to pay **every** hard cost at once (steel molds, UL/ETL thermal listing, FCC RF testing, motor/thermal reliability, customer support, and food-process validation). Instead, sequence the product so each stage proves demand and funds the next:

| Stage  | Product                                | What ships                                                                                                 | Electrical / RF Cert                                                                                   | Target Customer Price                                                         | Release Gate                                                    |
| ------ | -------------------------------------- | ---------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------ | ----------------------------------------------------------------------------- | --------------------------------------------------------------- |
| **0**  | Bench Rig                              | Internal prototype only (`discard-only`)                                                                   | None                                                                                                   | N/A                                                                           | Weeks 1–6 gates passed + real pulp/okara audit                  |
| **1A** | **Second Press Core** (Mechanical)     | Perforated cassette + self-wiping 2.0 mm spreader + manual lever/cavity press + silicone liner             | None (no mains power, no radio) — verify food-contact material compliance                              | Target `$69–$99` **only if quoted BOM supports margin**                       | 10+ home testers beat hand spreading & finish cleanup < 2 min   |
| **1B** | **Second Press Core+** (Optional Puck) | Core + clip-on magnetic BLE timer/scale puck (battery, logs batch intake & timeouts)                       | FCC Part 15 Subpart B (host + pre-certified module) + battery safety (e.g. UN 38.3 shipping if Li-ion) | Target `$99–$139` (unquoted)                                                  | Core 1A proves repeat weekly use & users actually want logging  |
| **2**  | **Open Refill Packs** (Optional)       | Pre-portioned, lab-verified low-$a_w$ dry binder/protein pouches; **no DRM lock-in**                       | Food facility / cGMP / allergen labeling (separate legal track from hardware!)                         | Consumable subscription or multipack                                          | Process authority sign-off + commercial co-packer quotes        |
| **3**  | **Second Press One** (Flagship Tower)  | Vertical countertop unit: PTC + damper + Far-IR + load cell + dry hopper + motorized auger + ESP32-S3 dial | UL 1026 (or applicable NRTL/ETL listing) + FCC Part 15 + NRTL factory inspection                       | **Likely `$299–$499+` small batch** unless COGS hits ~$70–$90 (see BOM math!) | Core waitlist/sales + quoted factory BOM + tooling/cert capital |

> **Why Stage 1A is purely mechanical:** Removing mains heat and radios from your _first_ product eliminates ~$14,000–$33,000+ of UL/ETL/FCC lab fees and 2–4 months of lab queue time, while letting real people test whether they will actually press and dry pulp twice a week.

---

## 3. Widening the Input Funnel (Without Losing Safety Discipline)

Restricting Second Press to carrot pulp makes the market too tiny. Every added feedstock must still follow the same **source-locked** rule (clean food-grade input caught directly from its own machine, never mixed scrap bins):

1. **Nut / oat / soy milk okara** (Almond Cow, Nama, Soyabella, blender + nut bag) — often smoother, less fibrous, higher native protein, and binds more easily than carrot pulp. _Top candidate to test alongside carrot pulp in Week 1._
2. **Cold-press / centrifugal juicer pulp** (carrot, apple, beet, celery/ginger mixes) — fibrous, variable moisture; great stress test for wiper-roller tearing and clogging.
3. **Home-brewed spent grain** (barley/wheat mash after lautering) — seasonal/hobbyist niche, very high wet volume per session; check allergen labeling (gluten) and spoilage speed (sugary warm grain ferments fast!).
4. **Fruit smoothie / berry press pulp** — higher sugar, stickier on metal/silicone; watch caramelization and mold risk if $a_w$ stays too high.
5. **Keyed non-food craft cassette (future idea only)** — e.g., handmade seed paper or clay/pulp coasters using a physically different keyed frame that _cannot_ fit the food chute. Keep out of Stage 1 so food-safety messaging stays dead simple.

---

## 4. Two-Tier Ecosystem & Open Consumables

- **Hardware stays open.** Users can load bulk supermarket pea/whey protein, oat flour, or nut butter into the dry side. No chip-locked pods, no subscription wall, no "bricked appliance."
- **Optional Refill Packs** solve a real safety & convenience problem: home cooks often swap dry binder for wet honey/maple syrup and accidentally push bar $a_w$ into the mold zone. Pre-portioned, process-authority-reviewed packs remove guesswork for people who want it — without trapping anyone.
- **Keep food claims separate from hardware claims.** Selling a kitchen tool does not make you a food manufacturer. The moment you sell ingredient packs _or_ print shelf-life/nutrition guarantees on the box, food/feed regulations apply (see [REGULATORY_SAFETY.md](REGULATORY_SAFETY.md)).

---

## 5. Five Honest Challenges to Solve Early

| Challenge                             | Why it matters                                                                                              | How we de-risk it before tooling                                                                                         |
| ------------------------------------- | ----------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------ |
| **1. Volume vs. thickness**           | Dropping from 3 mm to 2 mm cuts a 100×100 mm sheet from **30 mL → 20 mL** (200×200 mm: **120 mL → 80 mL**). | Measure real household pulp volume in Week 1 so tray count/size matches one full session.                                |
| **2. Dry time hypothesis**            | Thinner ribbons shorten moisture diffusion, _maybe_ cutting time ~50% — unmeasured until tested.            | Week 3 compares 2 mm vs. 3 mm vs. flat tray using mass-loss curves and a plug meter.                                     |
| **3. Sticky auger jamming & cleanup** | Nut butter + protein powder compacts hard and traps residue inside screw threads.                           | Week 4 tests a simple lever/piston cavity press (Core) head-to-head against a cheap DC gearmotor auger (One).            |
| **4. Universal juicer dock fit**      | Every juicer chute has a different height, width, and overhang.                                             | Design Core with a removable catch liner / adjustable riser concept rather than promising magnetic snap-fit on day 1.    |
| **5. True `$279` flagship economics** | At small batch (500–2,000 units), tooling amortization + retail markup pushes prices well above `$279`.     | Run `python3 scripts/bom_summary.py` and replace every `ESTIMATE` line with real supplier quotes before announcing MSRP. |

---

## 6. Go / No-Go Gates (Do Not Skip)

- **Gate A (End of Week 2):** Do you (and ideally 3–5 friends) actually generate clean pulp 2+ times/week, _and_ does the 2.0 mm spreader beat hand spreading in 4/5 trials? If not, rethink the input or mechanism.
- **Gate B (End of Week 4):** Does the perforated cassette beat a flat tray in drying speed/uniformity _and_ wash cleanly in under 2 minutes with no tools? Does the portion press hit `40 ± 2 g` repeatably?
- **Gate C (End of Week 6):** Does a food process specialist confirm a realistic path to safe eat-fresh/refrigerated and/or future shelf-stable recipes?
- **Gate D (Before Core tooling deposit):** At least 2 supplier quotes confirming unit COGS + soft/hard tooling, food-contact material declarations (e.g. FDA 21 CFR compliant silicone & 304 stainless), and real demand signal (waitlist/pre-orders) from people who want to buy _Core Mechanical_.
- **Gate E (Before One engineering freeze):** Core has real repeat buyers, quoted One COGS hits your chosen channel multiplier (`DTC ≥ 3.0–4.0×`, `retail ≥ 4.5–6.0×`), and you have budget set aside for UL/ETL + FCC + production tooling (`$30k–$100k+`).
