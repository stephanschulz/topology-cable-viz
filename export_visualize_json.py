#!/usr/bin/env python3
"""Regenerate visualize_points.json from Cable_Lengths_IDs.csv (run after CSV edits)."""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CSV_PATH = ROOT / "Cable_Lengths_IDs.csv"
OUT_PATH = ROOT / "visualize_points.json"


def main():
    out = []
    with CSV_PATH.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                px = float(row["px"])
                py = float(row["py"])
                pz = float(row["ceil_to_socket_length"])
                cable = float(row["cablelength(M)"])
                c2w = float(row["ceiling_to_wall_m"])
                wr = float(row["wall_run_m"])
                h = cable - pz
                if h < 0:
                    continue
                out.append(
                    {
                        "id": int(row["ID"]),
                        "px": px,
                        "py": py,
                        "pz": pz,
                        "cable": cable,
                        "hRem": round(h, 6),
                        "c2w": round(c2w, 6),
                        "wallRun": round(wr, 6),
                        "strut": int(row["Strut"]),
                        "dimmer": int(row["Dimmer"]),
                        "label": row.get("Label", ""),
                    }
                )
            except (KeyError, ValueError):
                pass
    OUT_PATH.write_text(json.dumps(out), encoding="utf-8")
    print(f"Wrote {len(out)} points → {OUT_PATH.name}")


if __name__ == "__main__":
    main()
