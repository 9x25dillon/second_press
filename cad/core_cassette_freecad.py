#!/usr/bin/env python3
"""Parametric Second Press Core Cassette — calculator AND FreeCAD 3D generator.

Mode 1 (plain Python, works anywhere):
    python3 cad/core_cassette_freecad.py --calc

Mode 2 (inside FreeCAD, exports STEP + STL files to cad/out/):
    freecadcmd cad/core_cassette_freecad.py
    (or open inside FreeCAD GUI as a Python macro)

Single source of truth: cad/core_cassette_params.json
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

CAD_DIR = Path(__file__).resolve().parent
PARAMS_PATH = CAD_DIR / "core_cassette_params.json"


def load_params() -> dict:
    with PARAMS_PATH.open(encoding="utf-8") as f:
        return json.load(f)


def print_calculations(p: dict) -> None:
    print(f"=== {p['design_name']} — Geometry & Batch Check ===")
    wall = p["border_wall_mm"]
    t_new = p["sheet_thickness_mm"]
    t_old = p["baseline_thickness_mm"]
    dry_frac = p["est_dry_recovery_fraction"]
    wet_dens = p["est_wet_density_g_per_ml"]
    batch_flake_g = p["target_bar_flake_g"] * p["bars_per_batch"]
    est_wet_needed_g = batch_flake_g / dry_frac
    est_wet_needed_ml = est_wet_needed_g / wet_dens

    print(
        f"Assumed dry recovery (UNVERIFIED, measure in Week 3!): {dry_frac * 100:.0f}% "
        f"| Est wet density: {wet_dens:.2f} g/mL"
    )
    print(
        f"Target batch: {p['bars_per_batch']} bars x {p['target_bar_flake_g']:.1f} g flakes = "
        f"{batch_flake_g:.1f} g dry -> ~{est_wet_needed_g:.0f} g (~{est_wet_needed_ml:.0f} mL) wet pulp"
    )
    print()

    configs = [
        ("Week 2 Test Coupon", p["opening_width_mm"], p["opening_length_mm"]),
        ("Full Core Cassette", p["full_opening_width_mm"], p["full_opening_length_mm"]),
    ]
    for label, w, length in configs:
        outer_w = w + 2.0 * wall
        outer_l = length + 2.0 * wall
        vol_new_ml = (w * length * t_new) / 1000.0
        vol_old_ml = (w * length * t_old) / 1000.0
        trays_for_batch = est_wet_needed_ml / vol_new_ml
        print(
            f"{label}: opening {w:.0f}x{length:.0f} mm | outer {outer_w:.0f}x{outer_l:.0f} mm"
        )
        print(
            f"  At {t_new:.1f} mm: {vol_new_ml:.1f} mL/tray (~{trays_for_batch:.2f} trays per 4-bar batch)"
        )
        print(f"  At {t_old:.1f} mm: {vol_old_ml:.1f} mL/tray (Concept 0.1 baseline)")
        if label == "Full Core Cassette":
            print("  Air-fryer / dehydrator flat-area fit check (no handle):")
            for preset, (fw, fl) in p["air_fryer_presets_mm"].items():
                fits_direct = outer_w <= fw and outer_l <= fl
                fits_rot = outer_w <= fl and outer_l <= fw
                status = "FITS" if (fits_direct or fits_rot) else "TOO WIDE"
                print(f"    - {preset:28s} ({fw:>3.0f}x{fl:<3.0f} mm): {status}")
        print()

    # Exact Concept 0.1 reference check (200x200 mm)
    v200_2 = (200 * 200 * 2.0) / 1000.0
    v200_3 = (200 * 200 * 3.0) / 1000.0
    print(
        f"Reference 200x200 mm tray: {v200_3:.0f} mL @ 3.0 mm vs {v200_2:.0f} mL @ 2.0 mm (-33% vol/tray)"
    )
    print(
        "Tip: Edit cad/core_cassette_params.json after Week 1 pulp audit & basket measurement."
    )


def build_freecad_parts(p: dict) -> None:
    """Create the 3 Week-2 coupon parts (Tray, Frame, Wiper) inside FreeCAD and export STEP/STL."""
    import FreeCAD as App  # type: ignore
    import Part  # type: ignore
    import Mesh  # type: ignore

    out_dir = CAD_DIR / "out"
    out_dir.mkdir(exist_ok=True)

    doc = App.newDocument("SecondPress_Core_Coupon")

    w = float(p["opening_width_mm"])
    l = float(p["opening_length_mm"])
    wall = float(p["border_wall_mm"])
    t_gap = float(p["sheet_thickness_mm"])
    t_base = float(p["tray_base_thickness_mm"])
    rail_h = float(p["rail_height_mm"])
    overlap = float(p["wiper_overlap_mm"])
    wiper_d = float(p["wiper_depth_mm"])
    wiper_h = float(p["wiper_height_mm"])
    clr = float(p["clearance_mm"])
    hole_d = float(p["perf_hole_dia_mm"])
    pitch = float(p["perf_pitch_mm"])
    handle_l = float(p["handle_length_mm"])

    outer_w = w + 2.0 * wall
    outer_l = l + 2.0 * wall

    # Part A: Flat perforated drying tray plate (+ front pull tab)
    tray_plate = Part.makeBox(outer_w, outer_l, t_base)
    tab_w = outer_w * 0.45
    tab = Part.makeBox(tab_w, handle_l, t_base)
    tab.translate(App.Vector((outer_w - tab_w) / 2.0, -handle_l, 0))
    tray = tray_plate.fuse(tab)

    # Cut perforation grid inside the opening (keep clear margin from walls)
    margin = 4.0
    hole_r = hole_d / 2.0
    x = wall + margin
    while x <= wall + w - margin:
        y = wall + margin
        while y <= wall + l - margin:
            cyl = Part.makeCylinder(hole_r, t_base + 1.0, App.Vector(x, y, -0.5))
            tray = tray.cut(cyl)
            y += pitch
        x += pitch

    # Part B: Removable frame / rail border (sits flush at z = t_base)
    frame_outer = Part.makeBox(outer_w, outer_l, rail_h)
    frame_inner = Part.makeBox(w, l, rail_h + 1.0)
    frame_inner.translate(App.Vector(wall, wall, -0.5))
    frame = frame_outer.cut(frame_inner)
    frame.translate(App.Vector(0, 0, t_base))

    # Part C: Self-wiping straightedge bridge (rests on frame rails; blade hangs down leaving t_gap!)
    wiper_total_w = w + 2.0 * overlap
    rail_top_z = t_base + rail_h
    bridge = Part.makeBox(wiper_total_w, wiper_d, wiper_h - rail_h)
    bridge.translate(App.Vector(wall - overlap, (outer_l - wiper_d) / 2.0, rail_top_z))

    # Hanging blade enters the opening down to z = t_base + t_gap
    blade_w = w - 2.0 * clr
    blade_drop = rail_h - t_gap
    blade = Part.makeBox(blade_w, wiper_d * 0.6, blade_drop)
    blade.translate(
        App.Vector(wall + clr, (outer_l - wiper_d * 0.6) / 2.0, t_base + t_gap)
    )
    wiper = bridge.fuse(blade)

    for name, shape in [
        ("PartA_Perforated_Tray", tray),
        ("PartB_Slide_Frame", frame),
        ("PartC_Wiper_Bridge", wiper),
    ]:
        obj = doc.addObject("Part::Feature", name)
        obj.Shape = shape
        step_path = str(out_dir / f"{name}.step")
        stl_path = str(out_dir / f"{name}.stl")
        shape.exportStep(step_path)
        Mesh.export([obj], stl_path)
        print(f"Exported {step_path} and {stl_path}")

    doc.recompute()
    fcstd_path = str(out_dir / f"{p['design_name']}.FCStd")
    doc.saveAs(fcstd_path)
    print(f"Saved FreeCAD document: {fcstd_path}")


def main() -> None:
    params = load_params()
    if "--calc" in sys.argv:
        print_calculations(params)
        return
    try:
        import FreeCAD  # noqa: F401
    except ImportError:
        print(
            "FreeCAD module not in plain python3 environment; showing calculations instead.\n"
        )
        print_calculations(params)
        print(
            "\nTo export STEP/STL files, run: freecadcmd cad/core_cassette_freecad.py"
        )
        return
    build_freecad_parts(params)


if __name__ == "__main__":
    main()
