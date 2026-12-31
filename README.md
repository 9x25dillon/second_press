# Second Press — Path to Product (Concept 0.2)

Second Press turns clean, fresh kitchen pulp — juicer pulp, nut/oat-milk okara, smoothie pulp, or home-brewed spent grain — into repeatable dried flakes and portioned bars without asking people to babysit three separate gadgets.

Right now, this project is at **Concept 0.2**: moving carefully from the Concept 0.1 bench plan (`Second-Press.pdf`, preserved untouched) toward a **safe, legal, affordable first product** that can actually reach people's counters.

> **Safety rule for every prototype right now:** Bench samples are **discard-only**. Do not eat, feed to pets, sell, or claim shelf life for output until the full recipe, equipment, packaging, and storage process is validated by a qualified food process authority.

---

## Why Core comes before One

To make Second Press **available** without burning $50k–$100k+ upfront on steel molds, UL/ETL lab testing, and unvalidated food liability, the launch splits into three honest stages:

1. **Stage 0 — Weeks 1–6 Bench Proof (you are here):** Measure real pulp yields, prove 2.0 mm vs. 3.0 mm spreading and drying, test bar portioning/extrusion, verify fail-closed firmware logic, and send logs to a process authority. Zero tooling spend.
2. **Stage 1 — Second Press Core (ships first):** A **mechanical retrofit kit** (perforated drying cassette + self-wiping spreader + manual portion press) sized to fit inside air fryers and box dehydrators people already own.
   - **Core Mechanical** has no plug-in heater and no radio — skipping UL/ETL appliance listing and FCC RF testing so you can ship far sooner.
   - **Core+ (optional upgrade):** adds a clip-on Bluetooth scale/timer puck (triggers FCC Part 15 Subpart B testing).
3. **Stage 2 — Second Press One (countertop tower):** Only built once Core proves real demand, real repeat usage, quoted factory pricing, and funding for tooling + UL/ETL/FCC compliance.

---

## Folder Guide

| Path                                                                 | What it is                                                                             |
| -------------------------------------------------------------------- | -------------------------------------------------------------------------------------- |
| [Second-Press.pdf](Second-Press.pdf)                                 | Original Concept 0.1 spec (5 pages, preserved untouched)                               |
| [Second-Press-0.2.pdf](Second-Press-0.2.pdf)                         | Upgraded Concept 0.2 visual engineering & launch spec (8 pages)                        |
| [docs/PRODUCT_STRATEGY.md](docs/PRODUCT_STRATEGY.md)                 | Two-tier rollout, target users, open consumables, go/no-go gates                       |
| [docs/REGULATORY_SAFETY.md](docs/REGULATORY_SAFETY.md)               | Plain-English guide to food safety, water activity, pet treats, UL/ETL, FCC            |
| [docs/WEEKLY_TESTS.md](docs/WEEKLY_TESTS.md)                         | Weeks 1–6 pass/fail sprint adapted for Core + multi-feedstock                          |
| [docs/PROCESS_AUTHORITY_PACKET.md](docs/PROCESS_AUTHORITY_PACKET.md) | Fillable checklist to send a food process specialist in Week 6                         |
| [bom/core_kit_bom.csv](bom/core_kit_bom.csv)                         | Itemized Core Kit cost estimates (unquoted ranges)                                     |
| [bom/one_flagship_bom.csv](bom/one_flagship_bom.csv)                 | Itemized One tower cost & NRE estimates (unquoted ranges)                              |
| [bom/pricing_assumptions.md](bom/pricing_assumptions.md)             | How BOM, tooling, cert, and retail markup turn into a real price tag                   |
| [data/](data/)                                                       | Ready-to-fill CSV logs for Weeks 1, 2, and 3                                           |
| [cad/](cad/)                                                         | Parametric FreeCAD script, single-source dimensions JSON, and fit spec                 |
| [firmware/](firmware/)                                               | Hardware-independent fail-closed controller (Python simulator + ESP32-S3 C++ scaffold) |
| [scripts/bom_summary.py](scripts/bom_summary.py)                     | Calculator rolling up BOMs, tooling amortization, and implied retail prices            |
| [spec/second_press_02.html](spec/second_press_02.html)               | Editable HTML/SVG source used to render `Second-Press-0.2.pdf`                         |

---

## Try What Works Today (fish shell)

All commands run from the repo root (`second_press/`) with zero extra installs:

```fish
# 1. See real BOM ranges, tooling amortization, and implied DTC/retail prices
python3 scripts/bom_summary.py

# 2. Check cassette volumes (2 mm vs 3 mm) and air-fryer clearance
python3 cad/core_cassette_freecad.py --calc

# 3. Run the fail-closed batch controller test suite (power cut, late refill, thermal dip, etc.)
python3 -m unittest firmware/test_state_machine.py -v

# 4. Watch an interactive demo of happy-path + fault-locked batches
python3 firmware/state_machine.py

# 5. Rebuild Second-Press-0.2.pdf after editing spec/second_press_02.html
chromium --headless=new --disable-gpu --no-pdf-header-footer --print-to-pdf=Second-Press-0.2.pdf spec/second_press_02.html
```

To generate 3D printable geometry once you tweak `cad/core_cassette_params.json`, run the FreeCAD script inside FreeCAD (`freecadcmd cad/core_cassette_freecad.py` or FreeCAD Macro GUI).

---

## Optional Next Step: Start Version Control

When you're ready to track changes with git (this folder isn't a repo yet):

```fish
git init
```

Only commit or push when you explicitly choose to.
