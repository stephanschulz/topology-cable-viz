#!/usr/bin/env python3
"""
Insert routing-segment columns into Cable_Lengths_IDs.csv matching the actual Blender cable path.

Blender cable has 4 segments (verified against lineID*.csv samples):
  seg 0→1:  vertical drop from socket to ceiling              = ceil_to_socket_length  (existing column)
  seg 1→2:  ceiling run along x to the long wall at WALL_X    = ceiling_to_wall_m      (new)
  seg 2→3 + seg 3→4: remainder along/past wall                = wall_run_m             (new)

Check per row:  cablelength(M) ≈ ceil_to_socket_length + ceiling_to_wall_m + wall_run_m

WALL_X = −3.6984481812  (constant across all Blender cable generators).

Recompute: python3 add_routing_columns_to_csv.py --force
"""
from __future__ import annotations

import argparse
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CSV_PATH = ROOT / "Cable_Lengths_IDs.csv"
BACKUP_SUFFIX = ".bak_routing"

WALL_X = -3.6984481812

OLD_COLS = ["to_long_wall_m", "to_short_wall_m", "horizontal_spare_m"]
NEW_COLS = ["ceiling_to_wall_m", "wall_run_m"]


def main() -> None:
    ap = argparse.ArgumentParser(
        description="Add Blender-matched routing columns to CSV"
    )
    ap.add_argument(
        "--force",
        action="store_true",
        help="Recompute even if routing columns already exist",
    )
    args = ap.parse_args()

    text = CSV_PATH.read_text(encoding="utf-8")
    if not text.strip():
        raise SystemExit("Empty CSV")

    with CSV_PATH.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames:
            raise SystemExit("No header")
        orig_fields = list(reader.fieldnames)
        rows = list(reader)

    if all(c in orig_fields for c in NEW_COLS) and not args.force:
        print("Routing columns already exist. Use --force to recompute.")
        return

    # Remove old columns (from previous model) and current NEW_COLS if --force
    drop = set(OLD_COLS + NEW_COLS)
    if args.force or any(c in orig_fields for c in drop):
        orig_fields = [c for c in orig_fields if c not in drop]
        for row in rows:
            for c in drop:
                row.pop(c, None)

    anchor = "ceil_to_socket_length"
    if anchor not in orig_fields:
        raise SystemExit(f"Missing column {anchor!r}")
    i = orig_fields.index(anchor) + 1
    fieldnames = orig_fields[:i] + NEW_COLS + orig_fields[i:]

    for row in rows:
        for key in NEW_COLS:
            row.pop(key, None)
        try:
            px = float(row["px"])
            pz = float(row["ceil_to_socket_length"])
            cable = float(row["cablelength(M)"])
        except (KeyError, ValueError):
            for c in NEW_COLS:
                row[c] = ""
            continue

        ceiling_to_wall = abs(px - WALL_X)
        wall_run = cable - pz - ceiling_to_wall
        if wall_run < -0.01:
            for c in NEW_COLS:
                row[c] = ""
            continue

        row["ceiling_to_wall_m"] = f"{ceiling_to_wall:.3f}"
        row["wall_run_m"] = f"{max(0.0, wall_run):.3f}"

    bak = CSV_PATH.with_suffix(CSV_PATH.suffix + BACKUP_SUFFIX)
    if not bak.exists():
        bak.write_text(text, encoding="utf-8")
        print(f"Backup → {bak.name}")

    with CSV_PATH.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, quoting=csv.QUOTE_MINIMAL)
        w.writeheader()
        w.writerows(rows)

    print(f"Wrote {len(rows)} rows → {CSV_PATH.name}")
    print(f"Long wall x = {WALL_X:.10f}")
    print(f"Columns: ceil_to_socket_length + ceiling_to_wall_m + wall_run_m ≈ cablelength(M)")


if __name__ == "__main__":
    main()
