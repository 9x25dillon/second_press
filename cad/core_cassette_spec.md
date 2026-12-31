# Core Cassette Mechanical Architecture (v0.2)

This is the first real physical object to build and test (Weeks 2–3). Everything is designed around **two rules**:

1. **Easy to wash** — flat faces, generous corner fillets (`≥ 2 mm` radius on production parts), zero permanent hinges, zero trapped channels.
2. **Easy to prototype safely** — start with the **`100 × 100 mm`** test coupon (matches Concept 0.1's worksheet!), prove spreading and release, then scale to the **`170 × 170 mm`** full cassette sized to fit most standard countertop air fryers.

---

## Parts (3 Simple Pieces)

| Part                               | Role                                                                                     | Prototype (Week 2–3, discard-only!)                                                                                         | Production Intent (Core 1A)                                                                                 |
| ---------------------------------- | ---------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------- |
| **A. Perforated Drying Tray**      | Holds the thin wet sheet and lets dry air hit both top and bottom faces                  | 3D-printed test plate (flat ribs/holes, room temp) OR off-the-shelf 304 SS fine mesh/perforated baking sheet for heat tests | Etched/stamped **304 stainless steel** (1.0–1.5 mm thick or framed mesh) — dishwasher safe, stays flat      |
| **B. Sliding Rail Frame**          | Surrounds the sheet, centers the wiper, lifts cleanly _or_ acts as slide-out tray cradle | PETG print (note: do **NOT** put standard PLA/PETG inside a hot air fryer! PLA softens ~60 °C; PETG ~75–80 °C)              | High-temp food-contact polymer (e.g., **glass-filled PP / PPSU / Tritan** rated well above dehydrate temps) |
| **C. Self-Wiping Bridge / Roller** | Sets the exact **`2.0 mm` gap** above the tray floor as the tray slides underneath       | Rigid PETG bar with removable silicone strip (compare straightedge vs. soft compliant lip)                                  | **Platinum-cured silicone** over a 304 SS axle/core (tool-free pop-out for washing)                         |

> **Prototype thermal safety warning:** Standard 3D-printed plastics are **NOT certified food-safe or oven/air-fryer safe**. Use 3D prints only for **room-temperature, discard-only spreading tests** (Week 2). For Week 3 heated air-fryer tests, switch to **metal/silicone** (e.g., perforated stainless steel + silicone mat/spacers)!

---

## Why 170 × 170 mm Opening (184 × 184 mm Outer)?

Check the exact math with `python3 cad/core_cassette_freecad.py --calc`:

- Outer width = `opening + 2 × border_wall` = `170 + 14` = **`184 mm`**.
- **Fits inside** a compact 4-qt square air fryer basket (`~195 × 195 mm` flat bottom), a standard 5–8 qt basket (`~215 × 215 mm`), and a standard box dehydrator (`~240 × 240 mm`).
- **Does NOT fit** a narrow dual-zone drawer (`~140 × 220 mm`) — if dual-zone buyers matter, a future `120 × 200 mm` rectangular SKU would cover them!
- **Capacity trade-off (be honest!):**
  - `100 × 100 × 2.0 mm` = **`20 mL`** (vs. **`30 mL`** at 3.0 mm).
  - `170 × 170 × 2.0 mm` = **`57.8 mL`** (vs. **`86.7 mL`** at 3.0 mm).
  - One 4-bar batch needs **`20 g` dry flakes** (`5 g × 4`). At an _unverified illustrative_ 18% dry recovery (`0.18`), that takes **`~111 g` wet pulp** (`~117 mL` at `0.95 g/mL`) — which is **~2 cassettes per 4-bar batch** at 2.0 mm! Stacking 2 perforated trays (with airflow spacers) is actually a **huge** design question to settle right after Week 1!

---

## Tolerance & Fit Rules (First Print)

- **Slide clearance:** `0.4 mm` per side between wiper notches and frame rails (adjust to `0.25–0.5 mm` after testing your printer).
- **Gap accuracy:** Measure finished printed gap with feeler gauges or a steel ruler + depth pin **before** testing — never trust the slicer height blindly!
- **Hole pattern:** `1.8 mm` holes on a `4.5 mm` pitch (let air through without losing wet pulp; test whether fibrous carrot pulp vs. smoother almond okara pushes through — may need finer mesh/slots for okara!).
