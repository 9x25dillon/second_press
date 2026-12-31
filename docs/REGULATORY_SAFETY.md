# Regulatory, Safety & Certification Map

> **Not legal advice.** This is a plain-English planning checklist so you know _which_ experts and rules apply before selling hardware, food packs, or making safety claims. Verify every requirement for your target country and U.S. state before commercial sale.

---

## 1. Core Distinction: Tool vs. Food vs. Claim

The regulations you trigger depend on **what you sell** and **what you promise**:

| What you sell                                                    | Primary rules triggered (U.S.)                                                                                                                                                                                                                                                       | Relative hurdle                                                                                |
| ---------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------- |
| **Core Mechanical Kit** (unpowered metal/silicone/plastic tool)  | Product safety / liability, **food-contact material compliance** (e.g. FDA 21 CFR food-contact grade 304 stainless, platinum-cured silicone, BPA-free plastics; migration/dishwasher specs), FTC truth-in-advertising on claims                                                      | **Lowest** — no UL/ETL electrical listing, no FCC RF testing, no food facility registration    |
| **Core+ BLE Scale/Timer Puck** (low-voltage battery electronics) | Everything above + **FCC Part 15 Subpart B** (SDoC unintentional radiator testing even with a pre-certified ESP32-S3 module; ~$2.5k–$5k est.) + battery transport/safety (e.g. UN 38.3 if shipping Li-ion)                                                                           | **Low–Moderate**                                                                               |
| **Second Press One** (mains AC countertop heated appliance)      | Everything above + **NRTL safety listing** (UL 1026 or applicable UL/ETL standard; ~$10k–$25k+ est.) + factory follow-up inspection setup (~$1.5k–$3k+ est.) + annual fees + FCC Part 15 + RoHS (if EU/CA)                                                                           | **High** ($14k–$33k+ lab/cert budget, 2–4+ months)                                             |
| **Optional Human Refill Packs** (pre-portioned food ingredients) | FDA food facility registration, **21 CFR Part 117** (cGMP / Preventive Controls as applicable), **allergen labeling** (Big 9 allergens), nutrition facts, state health rules (varies; cottage food laws vary by state and may not cover commercial co-packed/protein bars)           | **Moderate–High** (use a licensed co-packer if possible)                                       |
| **Finished Pet Treats** (if ever sold as food/feed)              | **Not cottage food.** Regulated as animal feed: **FDA CVM** (free facility registration, **21 CFR Part 507** CGMPs, GRAS/AAFCO-defined ingredients, no drug claims) + **state Dept. of Agriculture** feed license, per-SKU registration, guaranteed analysis label, and tonnage fees | **Moderate** — lighter than low-acid canned human food in some respects, but _still_ regulated |

_Key insight:_ Users making homemade pet treats or eat-fresh human snacks _for their own household_ with a hardware tool is completely different from _you_ manufacturing and selling food or pet treats. Do not bundle food packs into SKU 1 unless you intend to run a food business.

---

## 2. Water Activity ($a_w$) & Why Drying Sensors Cannot Certify Safety

**Water activity ($a_w$)** is a number from `0.00` to `1.00` measuring how much "free" water is available for microbes to grow. It is **not** the same as total moisture percentage.

| $a_w$ range     | What can happen                                                                                                           | Plain-English implication                                                                                                                          |
| --------------- | ------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------- |
| **> 0.85**      | Harmful bacteria including _Clostridium botulinum_ can grow (depending on pH/temp/oxygen)                                 | **Potentially hazardous / perishable** — requires validated refrigeration or thermal sterilization + sealing controls                              |
| **0.65 – 0.85** | Molds and dry-tolerant yeasts can grow; FDA uses `0.85` as a key shelf-stability boundary, _not_ a guarantee against mold | Spoilage/mold risk if packaged warm or humid; bars formulated here need validated controls/humectants/refrigeration                                |
| **0.60 – 0.65** | Slow growth of a few xerophilic molds/yeasts possible                                                                     | Still verify equilibrium $a_w$ after mixing binder + flakes!                                                                                       |
| **≤ 0.60**      | Microbial proliferation stops                                                                                             | **Warning:** Stopping growth does **not** kill pathogens! _Salmonella_ / _E. coli_ / heat-stable _Staph_ toxins can survive in dry food for months |

**Design consequence for Second Press:**

- A load cell (`dM/dt → 0`), exhaust humidity sensor, and IR thermopile can **compare runs** and detect anomalies (drift, stalled drying, door open).
- They **cannot** measure $a_w$ directly inside a bar, detect mold spores or toxins, or prove pathogen kill on arbitrary home produce.
- Any **room-temperature / shelf-stable** claim requires a **process authority** to validate the _exact_ feedstock, pretreatment/kill curve, drying endpoint, post-dry handling, binder formula, finished equilibrated $a_w$, and packaging.

---

## 3. Recommended Phase-by-Phase Claims Policy

| Phase                            | Safe, honest wording you can use (once tested)                                                                                                                                                                   | Claims to **refuse**                                                                                           |
| -------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------- |
| **Stage 0 (Bench)**              | "Mechanical prototype, discard-only test runs"                                                                                                                                                                   | Any tasting, safety, shelf-life, or nutrition claims                                                           |
| **Stage 1 (Core Kit)**           | "Spreads clean, fresh kitchen pulp into an even 2.0 mm sheet for your air fryer or dehydrator. Designed for prompt processing and easy washing. Follow validated extension recipes / refrigerate fresh batches." | "Kills bacteria", "safe for mystery scraps", "shelf-stable for 30 days", "detects spoiled food"                |
| **Stage 2 (Validated Profiles)** | Specific validated profile cards citing the exact process authority letter, ingredients, target equipment, cooling steps, and storage life (e.g., 48-hr refrigerated vs. validated low-$a_w$ ambient)            | Extending validated claims to unvalidated feedstocks or substitutions (e.g. swapping dry binder for wet honey) |

---

## 4. Reference Standards & Sources

From Concept 0.1 (`Second-Press.pdf`, p. 3 — preserved):

1. **FDA** — Selecting and serving produce safely
2. **UMN Extension** — Dehydrating produce safely
3. **CDC** — Staph food poisoning and heat-stable toxin
4. **Kausar et al. (2025)** — Apple and carrot pulp in bars _(used dried pulp in bars; does not validate a home appliance)_
5. **FDA** — Allergen removal from food-contact surfaces
6. **UMN Extension** — Water activity in mixed foods
7. **K-State Extension** — Working with a process authority

Additional launch-compliance references added in Concept 0.2: 8. **UL 1026** (general electric cooking/food appliances) / **UL 1082** (coffee/brewing-type heated appliances if liquid/steam-heavy) — consult an NRTL (UL / Intertek ETL) early to confirm the exact applicable standard for _One_ (budget range ~$10k–$25k+ plus ~$1.5k–$3k initial factory inspection, 8–16 weeks). 9. **FCC Part 15 Subpart B** (SDoC host testing even with a pre-certified ESP32-S3-WROOM-1 module; budget range ~$2.5k–$5k, 2–4 weeks). 10. **FDA CVM / 21 CFR Part 507 / AAFCO Model Regulations** — commercial animal feed / pet treat framework (free FDA facility registration, CGMPs, state licensing, per-SKU fees, guaranteed analysis labeling). 11. **FDA 21 CFR Parts 108 / 113 / 114 / 117 & State Cottage Food Laws** — commercial human food rules vs. dried-food exemptions (note: `a_w ≤ 0.85` exempts standard dried fruit from LACF/AF filing, _not_ from cGMPs, allergen control, or process validation of novel veggie/protein blends).
