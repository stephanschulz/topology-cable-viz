#!/usr/bin/env python3
"""
Sanity-check: cable length vs ceiling→socket drop + horizontal L-run (same rules as visualize.html).

Identity (Manhattan path at socket height, after vertical drop):
  cable = pz + leg1 + leg2 + spare
  hRem = cable − pz = leg1 + leg2 + spare   (horizontal slack from order length)

The orange L-run draws only leg1 + leg2 (to the target corner or until slack runs out).
Spare is horizontal cable not shown as an L segment.

Run: python3 verify_cable_routing.py
Optional: python3 verify_cable_routing.py --inset-cm 5
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent
JSON_PATH = ROOT / "visualize_points.json"


def legs_js(px0: float, py0: float, h_rem: float, wall_x: float, py_target: float) -> tuple[float, float, float, float]:
    """Match visualize.html computeLRunLegs — return leg1, leg2, x2, z2 in data px/py."""
    dist_to_wall = max(0.0, px0 - wall_x)
    leg1 = min(h_rem, dist_to_wall)
    rem = h_rem - leg1
    dz_want = py_target - py0
    leg2 = 0.0
    if rem > 0 and dz_want != 0:
        leg2 = min(rem, abs(dz_want))
    x2 = px0 - leg1
    if dz_want == 0:
        z2 = py0
    else:
        z2 = py0 + math.copysign(1.0, dz_want) * leg2
    return leg1, leg2, x2, z2


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--inset-cm", type=float, default=0.0, help="Left wall offset inside min px (same as UI slider)")
    ap.add_argument("--py-target", choices=("min", "max"), default="min", help="Toward min py (back) or max py (front)")
    args = ap.parse_args()

    raw = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    px_vals = [d["px"] for d in raw]
    py_vals = [d["py"] for d in raw]
    min_px, max_px = min(px_vals), max(px_vals)
    min_py, max_py = min(py_vals), max(py_vals)
    inset_m = args.inset_cm / 100.0
    wall_x = min_px + inset_m
    py_target = min_py if args.py_target == "min" else max_py

    balance_err = 0
    spare_list: list[float] = []
    reach = 0
    endpoints: set[tuple[float, float]] = set()

    for d in raw:
        pz = d["pz"]
        cable = d["cable"]
        h_rem = d["hRem"]
        leg1, leg2, x2, z2 = legs_js(d["px"], d["py"], h_rem, wall_x, py_target)
        used = leg1 + leg2
        spare = h_rem - used
        spare_list.append(spare)

        if abs(cable - (pz + leg1 + leg2 + spare)) > 1e-4:
            balance_err += 1

        eps = 2e-3
        if abs(x2 - wall_x) <= eps and abs(z2 - py_target) <= eps:
            reach += 1
        endpoints.add((round(x2, 4), round(z2, 4)))

    print("File:", JSON_PATH.name, "points:", len(raw))
    print(f"Plan: min_px={min_px:.4f} max_px={max_px:.4f}  min_py={min_py:.4f} max_py={max_py:.4f}")
    print(f"Routing: wall_x={wall_x:.4f} (inset {args.inset_cm:g} cm)  py_target={py_target:.4f} ({args.py_target})")
    print()
    print("Check: cable == pz + leg1 + leg2 + spare  (spare = unused horizontal slack)")
    print("  balance violations:", balance_err)
    print()
    print("Horizontal slack hRem = cable − pz  →  used on L = leg1+leg2  →  spare = hRem − used")
    print("  spare min / max / mean (m):", min(spare_list), "/", max(spare_list), "/", sum(spare_list) / len(spare_list))
    print("  routes reaching target corner (±2 mm):", reach, "/", len(raw))
    print("  unique plan endpoints (x2, z2):", len(endpoints))
    if len(endpoints) <= 5:
        print("  endpoints:", sorted(endpoints))
    print()
    if len(endpoints) == 1:
        print(
            "Note: A single shared endpoint means every run has enough horizontal slack to reach the "
            "chosen wall line and py target. It does NOT mean each order uses the full cable on the L: "
            "see spare values above."
        )


if __name__ == "__main__":
    main()
