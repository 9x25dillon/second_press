# Upgraded 6-Week Sprint (Core Kit Validation)

Every week ends with a **pass / revise / stop** decision. If a test fails, change **one** thing and repeat before moving forward.

> **Discard-only rule:** All Week 1–6 samples are for mechanical, thermal, and workflow testing only. Discard every sample after weighing and inspection. Do **not** taste or feed to pets.

---

## Week 1 — Multi-Feedstock Audit

**Goal:** Find out how much clean, recurring pulp your household _actually_ produces — and which two feedstocks deserve the design.

- **Log file:** [data/week1_feedstock_audit.csv](../data/week1_feedstock_audit.csv)
- **What to do:** For 7 days, weigh fresh edible pulp from **juicing**, **nut/oat/soy milk**, **smoothies**, and/or **spent grain** separately right after each session. Record wet mass (g), rough volume (mL), equipment used, and notes (fibrous, watery, sticky, oily). Discard each sample.
- **Why this matters:** A 200 × 200 × 2.0 mm sheet holds **80 mL** (vs. 120 mL at 3.0 mm). Week 1 tells you whether one session needs 1 cassette, 2 stacked cassettes, or a bigger frame.
- **Decision to advance:** Pick the **top 2 recurring clean sources** (must occur ≥ 2×/week combined). If most food waste is mixed scraps, stop and rethink the input.

---

## Week 2 — Roller-Cassette v1 vs. Frame vs. Hand

**Goal:** Prove whether a **2.0 mm self-wiping sliding cassette** spreads evenly enough to beat hand spreading _and_ Concept 0.1's 3.0 mm lift-off frame.

- **Log file:** [data/week2_depth_worksheet.csv](../data/week2_depth_worksheet.csv)
- **Test material A (controlled baseline):** Room-temperature smooth mashed potatoes (no heat, easy to probe cleanly).
- **Test material B (stress test):** Fresh top-2 feedstocks from Week 1 (e.g., carrot pulp + almond/oat okara).
- **Protocol:** Run **5 paired trials** per material. Alternate which method goes first. Measure exact equal starting mass (`20 mL` at 2.0 mm or `30 mL` at 3.0 mm for a 100 × 100 mm test window). Probe 5 points (center + 4 points 15 mm in from each corner) to 0.5 mm precision. Bare spot = `0.0 mm`.
- **Proposed pass target:**
  - For 2.0 mm target: all 5 readings within **`1.5 – 2.5 mm`** (`±0.5 mm` band, matching 0.1's tolerance width!).
  - For 3.0 mm baseline: all 5 readings within **`2.5 – 3.5 mm`**.
  - Pass if **≥ 4 of 5 guided/cassette trials qualify** AND its **median thickness range** across 5 trials beats hand spreading.
  - Cleanup check on real pulp: tool-free disassembly and rinse with **zero visible residue** in **< 2 minutes** (tightened from 0.1's 5-min gate).

---

## Week 3 — Air-Fryer / Impingement Dry Benchmark

**Goal:** Test whether **2.0 mm perforated cassette + air fryer (dehydrate mode)** actually dries faster and more evenly than **3.0 mm** and a **plain flat tray**.

- **Log file:** [data/week3_dry_benchmark.csv](../data/week3_dry_benchmark.csv)
- **Setup:** Unmodified countertop air fryer (dehydrate mode, follow manual) vs. unmodified box dehydrator with fruit-leather tray. Plug-in energy meter (Kill-A-Watt or equivalent). Scale accurate to `0.1 g`.
- **Protocol:** Run **3 matched, discard-only trials** per setup using equal starting wet mass per area. Log ambient humidity/temp, start mass (tare subtracted), intermediate weigh-ins, end mass, total time, plug-meter Wh, and **center vs. edge mass-loss %**.
- **Formula (from Concept 0.1):**
  `mass_loss_pct = 100 × (start_mass_g - end_mass_g) / start_mass_g`
  `edge_center_gap_pp = abs(edge_loss_pct - center_loss_pct)`
- **Proposed pass target:**
  - Measure honestly — test the `"~50% faster"` hypothesis rather than assuming it!
  - Edge-to-center gap **< 5 percentage points** (upgraded from 0.1's `> 10 pp investigate` flag).
  - Track actual **dry flake recovery ratio** (dry g ÷ wet g) — this sizes the dry hopper & bar ratio!

---

## Week 4 — Portion Press (Core) vs. Low-RPM Auger (One)

**Goal:** Compare a simple **manual lever/cavity press** (what Core ships) against a benchtop **`$12–$20` DC gearmotor auger extruder** (candidate for One) using a fresh non-edible test mix matching sticky bar consistency.

- **Test mix example:** Recovered dry flakes (discard batch) + dry protein/flour proxy + binder proxy (or test dough matching peanut-butter/oat bar tackiness). Label clearly `DO NOT EAT`.
- **Measure:**
  1. Mass of 4 formed bars/bites (target: **`40 ± 2 g`** per bar; log spread).
  2. Force/jamming events (current draw in amps if motorized; hand force feels reasonable?).
  3. Tool-free disassembly + wash time (**target < 60 seconds** for auger/barrel and press; check screw roots for trapped oily paste!).
- **Decision to advance:** Keep the **manual press** for Core if auger cleanup exceeds 2 minutes or jams repeatedly — don't drag a finicky auger into your first launch.

---

## Week 5 — Deterministic Fail-Closed Controller Bench Test

**Goal:** Upgrade Concept 0.1's paper fault panel to a **working state machine** — first in software right now ([firmware/state_machine.py](../firmware/state_machine.py)), then wired on a breadboard (`ESP32-S3` + `HX711` load cell + `DS18B20` / IR thermopile + reed switch lid interlock + momentary reset button).

- **Mandatory fault tests (all must fail closed):**
  1. **Late refill past intake cutoff** → reject run, lock chute, log `ERR_LATE_REFILL`.
  2. **Simulated power drop / brownout mid-cycle** → persist/restore fault or boot directly into `DISCARD_LOCKED`, block auto-restart, log `ERR_POWER_LOSS`.
  3. **Mid-cycle temperature dip below validated floor** → abort immediately, lock chute, log `ERR_THERMAL_FLOOR`.
  4. **Sensor disconnect / NaN / stuck value** → abort immediately, log `ERR_SENSOR_FAULT`.
  5. **Lid opened mid-treatment** → abort or halt per profile rule, log `ERR_LID_OPEN`.
  6. **Recovery check:** Confirm chute remains locked until _both_ cassette removal AND explicit operator reset occur!

---

## Week 6 — Process Authority & Core Kit Readiness Review

**Goal:** Decide honestly whether to spend money on Core prototypes/tooling — and hand clean evidence to a food process authority.

- **Deliverables:**
  1. Filled [PROCESS_AUTHORITY_PACKET.md](PROCESS_AUTHORITY_PACKET.md) with real Week 1–3 data + 2–3 target low-$a_w$ binder formulas.
  2. Updated `bom/core_kit_bom.csv` with **actual vendor quotes** (at least 2 suppliers per custom part).
  3. Decision:
     - **Go to Core 1A Pilot (10–25 kits):** Only if Weeks 1–4 pass _and_ real testers agree they would pay the _actual_ markup price for Core Mechanical.
     - **Revise:** Pick the single weakest metric and rerun that week.
     - **Pause / Pivot:** If household yield is too small or drying takes too much energy/effort compared to composting.
