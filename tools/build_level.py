#!/usr/bin/env python3
"""Build AURORA CIRCUIT: a medium-difficulty, heavily decorated GD 2.2 level."""
from __future__ import annotations
import base64, gzip, plistlib
from pathlib import Path

OUT = Path("dist/AURORA_CIRCUIT.gmd")
objects: list[str] = []

# All object positions are snapped to GD's 30-unit editor grid.
def obj(oid: int, x: float, y: float, **props: object) -> None:
    x = round(round(x / 30) * 30, 2)
    y = round(round(y / 30) * 30, 2)
    fields = {"1": oid, "2": x, "3": y}
    fields.update({str(k): v for k, v in props.items()})
    objects.append(",".join(f"{k},{v}" for k, v in sorted(fields.items(), key=lambda p: int(p[0]))) + ";")

def block(x, y, sx=1, sy=1, color=1001, z=0, rot=None):
    p = {"21": 1004, "22": color, "24": z}
    if sx != 1: p["128"] = sx
    if sy != 1: p["129"] = sy
    if rot is not None: p["6"] = rot
    obj(1, x, y, **p)

def spike(x, y=30, color=1009, rot=None):
    p = {"21":1004, "22":color}
    if rot is not None: p["6"] = rot
    obj(8, x, y, **p)

def orb(oid, x, y, color=1004):
    obj(oid, x, y, **{"21":1004, "22":color, "24":1})

def build():
    end_x = 10800
    # Solid floor with intentional, clearly signposted gaps.
    gaps = [(1830,1890),(3540,3600),(5250,5340),(6960,7020),(8670,8760),(10110,10170)]
    for x in range(0, end_x+30, 30):
        if not any(a <= x <= b for a,b in gaps):
            block(x, 15, color=1001)

    # Seven readable gameplay phrases. Mostly single hazards; occasional doubles
    # are preceded by an orb or a wider approach.
    phrases = [
      [330,630,930,1230,1530],
      [2100,2400,2700,3000,3300],
      [3780,4080,4380,4680,4980],
      [5550,5850,6150,6450,6750],
      [7200,7500,7800,8100,8400],
      [8970,9270,9570,9870],
      [10320,10560],
    ]
    for si, xs in enumerate(phrases):
        for j,x in enumerate(xs):
            if j == 2 and si in (1,3,5):
                spike(x,30,1009); spike(x+30,30,1009)
            else:
                spike(x,30,1009 if si%2 else 1002)
        # Jump aids placed before selected raised beats.
        if si in (0,2,4,6):
            orb(36, xs[-2]-90, 150, 1004)
        else:
            orb(84, xs[1]-90, 180, 1009)

    # Low platforms create varied jumps; avoid stacking on top of spikes.
    for x in (1500,3210,4920,6630,8340,9810):
        block(x,75,1.8,0.45,1002,1)
        block(x+60,135,0.55,0.35,1004,1)

    # Six visual chapters: different skyline silhouettes and framed vistas.
    chapters = [
      (120,1680,1001,1004),(1920,3390,1009,1004),
      (3630,5100,1002,1004),(5400,6810,1001,1009),
      (7080,8520,1009,1002),(8820,10680,1002,1004)
    ]
    for ci,(a,b,tint,glow) in enumerate(chapters):
        # Repeating ceiling ribs, with alternating heights for a deliberate rhythm.
        for n,x in enumerate(range(a,b+1,180)):
            h = 390 if n%2==0 else 480
            block(x,h,0.48,0.22,tint,2)
            block(x+30,h+60,0.18,0.65,glow,2)
        # Large portal-like architectural frames, purely decorative and above route.
        for x in (a+60,(a+b)//2,b-60):
            block(x,270,0.22,1.35,tint,2)
            block(x,510,1.05,0.18,glow,2)
            block(x+60,390,0.18,0.72,tint,2)
        # Layered distant skyline: stepped silhouettes, not random clutter.
        for n,x in enumerate(range(a+120,b-90,240)):
            height = 120 + (n%4)*60
            block(x,690+height/2,1.0,height/120,tint, -1)
            block(x+60,720+height/2,0.35,height/120,glow,-1)
        # Floating diamonds/chevrons above the play corridor.
        for x in range(a+150,b-90,360):
            block(x,600,0.22,0.22,glow,1,45)
            block(x+60,660,0.16,0.16,tint,1,45)

    # Distinct chapter separators: bright vertical light gates above the player.
    for x,c in ((1800,1004),(3510,1009),(5220,1004),(6930,1002),(8640,1004),(10080,1009)):
        block(x,420,0.12,2.4,c,3)
        block(x+60,420,0.12,2.4,1001,3)
        block(x+30,570,0.9,0.12,c,3)

    # Small foreground floor inlays make the route readable without visual noise.
    for x in range(120,end_x-120,180):
        if not any(a-60 <= x <= b+60 for a,b in gaps):
            block(x,60,0.7,0.12,1002 if (x//180)%2 else 1004,-1)

    # No experimental camera triggers or unknown trigger property IDs.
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
    encoded = base64.urlsafe_b64encode(gzip.compress(raw.encode(),mtime=0)).decode()
    level = {
      "k2":"AURORA CIRCUIT",
      "k3":base64.urlsafe_b64encode(b"Medium difficulty neon aurora circuit").decode(),
      "k4":encoded,"k5":"Koti","k7":4,"k8":0,"k16":1,"k21":2,"k23":3,
      "k50":40,"kCEK":4
    }
    OUT.parent.mkdir(parents=True,exist_ok=True)
    with OUT.open("wb") as f: plistlib.dump(level,f,fmt=plistlib.FMT_XML,sort_keys=False)
    print(f"Built {OUT}: {len(objects)} objects, {end_x} units")

if __name__ == "__main__":
    build()
