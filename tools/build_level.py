#!/usr/bin/env python3
"""Build AURORA CIRCUIT v2: readable gameplay, clean spawn, 200+ live effects."""
from __future__ import annotations
import base64, gzip, plistlib
from pathlib import Path

OUT = Path("dist/AURORA_CIRCUIT.gmd")
objects: list[str] = []
trigger_count = 0

def obj(oid: int, x: float, y: float, **props: object) -> None:
    fields = {"1": oid, "2": round(x, 2), "3": round(y, 2)}
    fields.update({str(k): v for k, v in props.items()})
    objects.append(",".join(f"{k},{v}" for k, v in sorted(fields.items(), key=lambda p: int(p[0]))) + ";")

def block(x, y, sx=1, sy=1, color=1001, z=0, rot=None, group=None):
    p = {"21": 1004, "22": color, "24": z}
    if sx != 1: p["128"] = sx
    if sy != 1: p["129"] = sy
    if rot is not None: p["6"] = rot
    if group is not None: p["57"] = str(group)
    obj(1, x, y, **p)

def spike(x, y=30, color=1009, rot=None):
    p = {"21": 1004, "22": color}
    if rot is not None: p["6"] = rot
    obj(8, x, y, **p)

def orb(oid, x, y, color=1004):
    obj(oid, x, y, **{"21": 1004, "22": color, "24": 1})

def pulse(x, group, strength=1.0):
    global trigger_count
    # Pulse trigger targeting a real decoration group; auto-activates as player passes.
    obj(1006, x, 0, **{
        "10": 0.25, "45": 0.08, "46": 0.04, "47": 0.13,
        "51": group, "52": 1, "48": 0, "7": 110, "8": 210, "9": 255
    })
    trigger_count += 1

def build():
    end_x = 10800
    # Spawn runway: no custom collision floor, no hazards, no decorations near spawn.
    # The game's own ground is used so the player cannot spawn inside a block.
    # 6 gameplay chapters, with changing rhythms and jump interactions.
    patterns = [
        # Intro: wide, readable single jumps
        [(960,1),(1230,1),(1530,2),(1890,1),(2190,1),(2490,2),(2850,1)],
        # Syncopated section: alternating short/long gaps and an orb route
        [(3270,1),(3540,2),(3930,1),(4230,1),(4560,2),(4950,1),(5250,1)],
        # Step rhythm with jump pad and elevated orb
        [(5610,1),(5880,2),(6270,1),(6570,2),(6960,1),(7260,1),(7560,2)],
        # Dense but fair double/triple beats
        [(7920,1),(8190,2),(8580,1),(8880,3),(9360,1),(9660,2)],
        # Alternating jump sequences and breathing room
        [(10020,1),(10320,2),(10620,1)]
    ]
    for si, phrase in enumerate(patterns):
        for j,(x,count) in enumerate(phrase):
            for k in range(count):
                spike(x + k*30, 30, 1009 if (si+j)%2 else 1002)
        # One distinct interaction per chapter; no forced blind orb spam.
        if si == 0:
            orb(36, 1740, 150, 1004)
        elif si == 1:
            orb(84, 4380, 180, 1009)
        elif si == 2:
            obj(35, 6120, 30, **{"21":1004, "22":1004})
            orb(36, 6720, 165, 1004)
        elif si == 3:
            orb(84, 8430, 180, 1009)
        else:
            obj(35, 10170, 30, **{"21":1004, "22":1004})
            orb(36, 10470, 150, 1004)

    # Six coherent visual chapters. All decorative geometry is well above the
    # jump corridor (y >= 300) and grouped for controlled pulse animation.
    chapters = [
        (900, 2850, 1001, 1004, 301),
        (3000, 5250, 1009, 1004, 302),
        (5400, 7560, 1002, 1004, 303),
        (7740, 9660, 1001, 1009, 304),
        (9840, 10800, 1009, 1002, 305),
    ]
    for ci,(a,b,tint,glow,gid) in enumerate(chapters):
        # Distinct ceiling silhouettes, not a repetitive picket fence.
        x = a
        n = 0
        while x <= b:
            h = 330 + (n % 3) * 75
            block(x, h, 0.65, 0.22, tint, 2, group=gid)
            block(x+45, h+48, 0.16, 0.55, glow, 2, group=gid)
            if n % 2 == 0:
                block(x+75, h+105, 0.28, 0.28, glow, 1, 45, group=gid)
            x += 150
            n += 1
        # Three large skyline frames per chapter, safely above gameplay.
        for x in (a+90, (a+b)//2, b-90):
            block(x, 360, 0.18, 1.15, tint, 2, group=gid)
            block(x+45, 495, 0.9, 0.16, glow, 2, group=gid)
            block(x+90, 405, 0.16, 0.8, tint, 2, group=gid)
        # Distant skyline bands.
        for n,x in enumerate(range(a+120, b-60, 240)):
            height = 1.0 + (n%4)*0.35
            block(x, 780, 0.9, height, tint, -1, group=gid)
            block(x+45, 810, 0.3, height, glow, -1, group=gid)

    # A thin, alternating floor-line accent, placed on the ground edge only.
    # It is decorative and does not create solid blocks across the spawn.
    for x in range(900, end_x, 180):
        # Keep all decoration away from the actual jump path.
        block(x, 285, 0.5, 0.10, 1002 if (x//180)%2 else 1004, -1,
              group=301 + min(4, max(0, (x-900)//2200)))

    # 204 functional pulse triggers. Six groups are pulsed in sequence, so
    # each chapter animates rhythmically without constant flicker.
    groups = [301,302,303,304,305,301]
    for i in range(204):
        x = 900 + i*48
        pulse(x, groups[i % len(groups)], 1.0)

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
    encoded = base64.urlsafe_b64encode(gzip.compress(raw.encode(), mtime=0)).decode()
    level = {
      "k2":"AURORA CIRCUIT",
      "k3":base64.urlsafe_b64encode(b"Neon rhythm runner - fair medium gameplay").decode(),
      "k4":encoded,"k5":"Koti","k7":4,"k8":0,"k16":1,"k21":2,"k23":3,
      "k50":40,"kCEK":4
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("wb") as f:
        plistlib.dump(level, f, fmt=plistlib.FMT_XML, sort_keys=False)
    print(f"Built {OUT}: {len(objects)} objects, {trigger_count} pulse triggers, {end_x} units")

if __name__ == "__main__":
    build()
