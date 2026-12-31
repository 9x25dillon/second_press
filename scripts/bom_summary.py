#!/usr/bin/env python3
"""Roll up unquoted BOM + NRE estimates into honest landed cost and price bands.

Reads:
  bom/core_kit_bom.csv
  bom/one_flagship_bom.csv

Zero external dependencies. Every figure printed comes straight from those CSVs.
"""

from __future__ import annotations

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BATCH_SIZES = (500, 2000, 5000, 10000)
DTC_MULT = 3.5  # Typical DTC rule of thumb: 3.0x - 4.0x
RETAIL_MULT = 5.0  # Typical wholesale/retail rule of thumb: 4.5x - 6.0x


def load_rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def summarize(rows: list[dict[str, str]], tiers: set[str], label: str) -> None:
    selected = [r for r in rows if r["tier"] in tiers]
    cogs_low = sum(float(r["qty"]) * float(r["unit_low_usd"]) for r in selected)
    cogs_high = sum(float(r["qty"]) * float(r["unit_high_usd"]) for r in selected)
    nre_low = sum(float(r["nre_low_usd"]) for r in selected)
    nre_high = sum(float(r["nre_high_usd"]) for r in selected)

    print(f"\n=== {label} ===")
    print(
        f"Direct unit COGS (parts+pack+labor+freight): ${cogs_low:,.2f} - ${cogs_high:,.2f}"
    )
    print(
        f"Upfront NRE (tooling + compliance labs):     ${nre_low:,.0f} - ${nre_high:,.0f}"
    )
    print(
        f"{'Batch':>7} | {'NRE/unit':>15} | {'Landed/unit':>17} | "
        f"{'DTC (3.5x)':>17} | {'Retail (5.0x)':>17}"
    )
    print("-" * 85)
    for qty in BATCH_SIZES:
        l_low = cogs_low + nre_low / qty
        l_high = cogs_high + nre_high / qty
        print(
            f"{qty:>7,} | "
            f"${nre_low / qty:>6.2f}-${nre_high / qty:<6.2f} | "
            f"${l_low:>7.2f}-${l_high:<7.2f} | "
            f"${l_low * DTC_MULT:>7.0f}-${l_high * DTC_MULT:<7.0f} | "
            f"${l_low * RETAIL_MULT:>7.0f}-${l_high * RETAIL_MULT:<7.0f}"
        )


def main() -> None:
    print("Second Press BOM & Pricing Reality Check")
    print("ALL VALUES ARE UNQUOTED ESTIMATES - replace CSV rows with vendor quotes!")
    core_rows = load_rows(ROOT / "bom" / "core_kit_bom.csv")
    one_rows = load_rows(ROOT / "bom" / "one_flagship_bom.csv")

    summarize(
        core_rows, {"core_mech"}, "Second Press Core (Mechanical Only - No UL/FCC)"
    )
    core_shared_nre = [
        r
        for r in core_rows
        if r["tier"] == "core_mech" or "food-contact" in r["part_name"].lower()
    ]
    summarize(
        core_shared_nre,
        {"core_mech", "core_puck"},
        "Core Mechanical + Food-Contact Lab Docs",
    )
    summarize(
        core_rows,
        {"core_mech", "core_puck"},
        "Second Press Core+ (Mechanical + BLE Scale/Timer Puck)",
    )
    summarize(
        one_rows, {"one_tower"}, "Second Press One (Flagship Heated Countertop Tower)"
    )

    print(
        "\nNote: Excludes ongoing annual NRTL fees, liability insurance, SaaS/app ops,"
    )
    print(
        "      process authority validation/challenge studies, and warranty reserves."
    )


if __name__ == "__main__":
    main()
