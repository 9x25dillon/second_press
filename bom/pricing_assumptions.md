# Pricing & Cost Assumptions (Plain-English Reality Check)

All numbers in `core_kit_bom.csv` and `one_flagship_bom.csv` are **UNQUOTED ESTIMATES** based on typical small-batch kitchen appliance economics — not vendor quotes. Treat them as guardrails until you get at least **2 real written quotes** per custom part.

---

## Why Retail Price Is Never Equal to BOM

A common trap in hardware pitches is dividing `$279` by `4` and assuming you have a `$70` BOM. In real life, a unit has to pay for **four** layers:

1. **Direct unit cost (COGS):** parts + assembly + packaging + inbound freight/duty + defect buffer.
2. **Amortized NRE (fixed upfront costs divided across the batch):**
   - Injection molds, stamping dies, silicone compression molds (`$15k–$65k+` for a countertop tower; much smaller for Core).
   - Safety/EMC certification (`$14k–$33k+` for a heated Wi-Fi/BLE appliance — `$0` UL/FCC for unpowered Core Mechanical!).
   - _Trap:_ If NRE is `$60,000` and your first batch is only `500` units, NRE alone adds **`$120/unit`**! At `5,000` units, it drops to **`$12/unit`**.
3. **Channel margin (how you sell it):**
   - **Direct-to-Consumer (DTC, your own site):** Typically needs **3.0× – 4.0×** landed unit cost to pay for payment fees, marketing/customer acquisition (CAC), shipping subsidies, returns, warranty replacements, and profit.
   - **Wholesale / Brick-and-Mortar Retail:** Typically needs **4.5× – 6.0×** landed unit cost so the distributor and retail store can keep their ~50%+ cut.
4. **Hidden ongoing costs NOT yet inside the CSVs:**
   - Annual NRTL factory follow-up inspections & mark licensing fees (often a few thousand dollars/year).
   - Product liability insurance (especially important for heated appliances & anything touching food).
   - Firmware/app maintenance, customer support, warranty replacements (~2–5% reserve).
   - Process authority review & lab $a_w$ / challenge testing (if validating specific recipes or future refill packs).

---

## How to Run the Calculator

```fish
python3 scripts/bom_summary.py
```

Look closely at the **Core Mechanical** vs. **Core+** vs. **One** tables it prints:

- At 2,000 units, **Core Mechanical** shows why a `$69–$99` DTC price tag is realistic to aim for — _without_ taking huge upfront risk.
- **Second Press One** shows why `"$65–$85 BOM / $279 retail"` is very optimistic at small batch (`500–2,000` units). To hit `$279` honestly, you either need **higher volume (5k–20k+)**, **strict DTC-only**, **value-engineering the chassis/auger**, or a **higher flagship price (e.g. `$349–$499`)**.
