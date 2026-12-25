#!/usr/bin/env python3
"""Build a compact Geometry Dash 2.2 .gmd opening prototype.

The output is a GDShare-style plist with a gzip+URL-safe-base64 level string.
Always import into a test copy first: trigger property IDs can vary by editor/version.
"""
from __future__ import annotations
import base64
import gzip
import plistlib
from pathlib import Path

OUT = Path("dist/NEON_RIOT_OPENING.gmd")
objects: list[str] = []

def obj(object_id: int, x: float, y: float, **props: object) -> None:
    fields = {"1": object_id, "2": round(x, 2), "3": round(y, 2)}
    fields.update({str(k): v for k, v in props.items()})
    objects.append(",".join(f"{k},{v}" for k, v in sorted(fields.items(), key=lambda p: int(p[0]))) + ";")

def block(x: float, y: float, *, sx=1, sy=1, color=1001, z=0, rotation=0) -> None:
    p = {"22": color, "21": 1004, "128": sx, "129": sy, "24": z}
    if rotation:
        p["6"] = rotation
    obj(1, x, y, **p)

def spike(x: float, y=30) -> None:
    obj(8, x, y, **{"22": 1009, "21": 1004})

def trigger(object_id: int, x: float, **props: object) -> None:
    obj(object_id, x, 345, **{"20": 1, "24": 0, **{str(k): v for k, v in props.items()}})

def build() -> None:
    # Main route: ground with three broad, visible gaps.
    gaps = [(900, 990), (1890, 1980), (2820, 2910)]
    for x in range(15, 3510, 30):
        if not any(a <= x <= b for a, b in gaps):
            block(x, 15, color=1001)
    for a, b in gaps:
        for x in range(a, b + 1, 30):
            block(x, 105, color=1001)
        obj(36, a - 90, 105, **{"22": 1002, "21": 1004})
    # Deliberately spaced hazards; avoid stacked surprise jumps in this easy intro.
    for x in (300, 570, 750, 1170, 1350, 1530, 2160, 2340, 2520, 3060, 3240):
        spike(x)
    for x in (420, 1440, 2430, 3150):
        block(x, 135, sx=1.15, sy=.28, color=1009, z=1)

    # Repeating industrial frames. All decor stays above the playable corridor.
    for start, end, tint in ((120, 780, 1001), (1110, 1770, 1009),
                             (2100, 2760, 1002), (3000, 3390, 1001)):
        for px in (start, start + 30, end - 30, end):
            for py in range(240, 661, 60):
                block(px, py, sx=.32, sy=.72, color=tint, z=2)
        for px in range(start + 60, end - 30, 60):
            block(px, 630, sx=.72, sy=.28, color=tint, z=2)
            block(px, 270, sx=.72, sy=.22, color=tint, z=2)
        for px in range(start + 90, end - 60, 120):
            block(px, 450, sx=.18, sy=3.8, color=1001, z=1)
    for cx, tint in ((450, 1001), (1440, 1009), (2430, 1002), (3240, 1001)):
        for dx, dy, scale in ((0,0,1),(-45,0,.55),(45,0,.55),(0,45,.55),(0,-45,.55)):
            block(cx+dx, 780+dy, sx=scale, sy=scale, color=tint, z=1, rotation=45)

    # 2.2 camera/time accents; validate these trigger properties in the target build.
    trigger(1913, 600, **{"371": 1.08, "10": .55, "30": 2})   # zoom
    trigger(1916, 1050, **{"28": 0, "29": 12, "10": .45, "30": 2}) # offset
    trigger(2015, 1500, **{"68": 3, "10": .55, "30": 2})     # rotate
    trigger(3608, 1860, **{"120": .75, "10": .45, "30": 2})  # timewarp
    trigger(3608, 2100, **{"120": 1.0, "10": .25, "30": 2})  # restore speed
    trigger(1913, 2460, **{"371": 1.14, "10": .5, "30": 2})
    trigger(2015, 3000, **{"68": -3, "10": .55, "30": 2})
    trigger(1913, 3300, **{"371": 1.0, "10": .45, "30": 2})

    # Level-string header with color channels.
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
        "k2": "NEON RIOT // OPENING",
        "k3": base64.urlsafe_b64encode(b"Dark neon industrial opening prototype").decode("ascii"),
        "k4": compressed,
        "k5": "Koti",
        "k7": 4,
        "k8": 0,
        "k16": 1,
        "k21": 2,
        "k23": 3,
        "k50": 40,
        "kCEK": 4,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("wb") as f:
        plistlib.dump(level, f, fmt=plistlib.FMT_XML, sort_keys=False)
    print(f"Wrote {OUT} with {len(objects)} objects")

if __name__ == "__main__":
    build()
