#!/usr/bin/env python3
"""Generate a longer, grid-aligned Geometry Dash 2.2 level prototype."""
from __future__ import annotations
import base64
import gzip
import plistlib
from pathlib import Path

OUT = Path("dist/NEON_RIOT_REWORK.gmd")
objects: list[str] = []

GRID = 30

def obj(object_id: int, x: float, y: float, **props: object) -> None:
    # Keep every position on the 30-unit grid; only explicit scale/rotation vary.
    x = round(round(x / GRID) * GRID, 2)
    y = round(round(y / GRID) * GRID, 2)
    fields = {"1": object_id, "2": x, "3": y}
    fields.update({str(k): v for k, v in props.items()})
    objects.append(",".join(f"{k},{v}" for k, v in sorted(fields.items(), key=lambda p: int(p[0]))) + ";")

def block(x: int, y: int, *, sx=1, sy=1, color=1001, z=0) -> None:
    props = {"21": 1004, "22": color, "24": z}
    if sx != 1: props["128"] = sx
    if sy != 1: props["129"] = sy
    obj(1, x, y, **props)

def spike(x: int, y=30, color=1009) -> None:
    obj(8, x, y, **{"21": 1004, "22": color})

def build() -> None:
    # 9,000 units: roughly a full minute-plus level, with a continuous readable route.
    end_x = 9000
    gaps = [(1470, 1530), (2940, 3000), (4410, 4500),
            (5880, 5940), (7350, 7410), (8370, 8430)]
    for x in range(0, end_x + GRID, GRID):
        if not any(a <= x <= b for a, b in gaps):
            block(x, 15, color=1001, z=0)

    # Six clear, evenly spaced gaps. No decorative cubes or spikes underneath the floor.
    for a, b in gaps:
        for x in range(a, b + GRID, GRID):
            block(x, 105, color=1001, z=0)

    # Main-route hazards: separated patterns, with consistent spacing and no stacked traps.
    patterns = [
        [300, 600, 900, 1200],
        [1770, 2070, 2370, 2670],
        [3240, 3540, 3840, 4140],
        [4710, 5010, 5310, 5610],
        [6180, 6480, 6780, 7080],
        [7650, 7950, 8190],
        [8550, 8790],
    ]
    for section, xs in enumerate(patterns):
        for i, x in enumerate(xs):
            # A few deliberate double-spike beats, never adjacent to a gap.
            if i == 2 and section in (1, 3, 5):
                spike(x, color=1009)
                spike(x + GRID, color=1009)
            else:
                spike(x, color=1009 if section % 2 else 1002)

    # Low, readable raised obstacles on the route; no floating clutter.
    for x in (1050, 2520, 3990, 5460, 6930, 7890):
        block(x, 45, sx=1.0, sy=1.0, color=1002, z=1)

    # Four distinct overhead industrial sections. Decoration is above the play lane only.
    sections = [
        (180, 1290, 1001), (1650, 2760, 1009),
        (3120, 4230, 1002), (4590, 5700, 1001),
        (6060, 7170, 1009), (7530, 8880, 1002),
    ]
    for idx, (start, stop, tint) in enumerate(sections):
        # Sparse overhead beams, aligned to the same grid.
        for x in range(start, stop + GRID, 180):
            block(x, 330, sx=0.55, sy=0.22, color=tint, z=2)
        for x in (start, stop):
            for y in (240, 300, 360, 420):
                block(x, y, sx=0.22, sy=0.55, color=tint, z=2)
        # One central light bar per section, not repeated piles of cubes.
        mid = ((start + stop) // 2 // GRID) * GRID
        block(mid, 510, sx=0.18, sy=1.5, color=1004, z=1)

    # A few high accent diamonds, safely outside the player corridor.
    for x, tint in ((750,1001), (2220,1009), (3690,1002),
                    (5160,1001), (6630,1009), (8100,1002)):
        obj(914, x, 660, **{"21":1004, "22":tint, "24":1, "6":45})

    # Keep the prototype free of unverified camera/time trigger property IDs:
    # incorrect 2.2 trigger fields can produce broken camera motion in some builds.

    header = (
        "kS38,"
        "1_8_2_12_3_24_6_1000|"
        "1_0_2_220_3_255_6_1001|"
        "1_255_2_45_3_155_6_1002|"
        "1_255_2_50_3_150_6_1009|"
        "1_245_2_250_3_255_6_1004"
        ",;"
    )
    raw = header + "".join(objects)
    compressed = base64.urlsafe_b64encode(gzip.compress(raw.encode("utf-8"), mtime=0)).decode("ascii")
    level = {
        "k2": "NEON RIOT // REWORK",
        "k3": base64.urlsafe_b64encode(b"Longer grid-aligned neon industrial level").decode("ascii"),
        "k4": compressed,
        "k5": "Koti",
        "k7": 4, "k8": 0, "k16": 1, "k21": 2, "k23": 3,
        "k50": 40, "kCEK": 4,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("wb") as f:
        plistlib.dump(level, f, fmt=plistlib.FMT_XML, sort_keys=False)
    print(f"Wrote {OUT} with {len(objects)} objects across {end_x} units")

if __name__ == "__main__":
    build()
