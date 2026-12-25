#!/usr/bin/env python3
"""NEON FORGE — physics-first Geometry Dash level generator."""
from __future__ import annotations
import base64, gzip, plistlib
from pathlib import Path

OUT = Path("dist/NEON_FORGE.gmd")
objects: list[str] = []
stats = {"cube": 0, "ball": 0, "ship": 0, "ufo": 0, "wave": 0, "triggers": 0}

def obj(oid, x, y, **p):
    d = {"1": oid, "2": round(x, 2), "3": round(y, 2)}
    d.update({str(k): v for k, v in p.items()})
    objects.append(",".join(f"{k},{v}" for k, v in sorted(d.items(), key=lambda q: int(q[0]))) + ";")

def block(x, y, sx=1, sy=1, c=1, d=2, z=0, group=None, solid=True):
    p = {"21": c, "22": d, "24": z}
    if sx != 1: p["128"] = sx
    if sy != 1: p["129"] = sy
    if group is not None: p["57"] = str(group)
    if not solid: p["121"] = 1
    obj(1, x, y, **p)

def spike(x, y=30, c=1, upside=False, count=1):
    for i in range(count):
        p = {"21": c, "22": 2}
        if upside: p["5"] = 1
        obj(8, x + i*30, y, **p)

def orb(oid, x, y, c=3):
    obj(oid, x, y, **{"21": c, "24": 1})

def deco(oid, x, y, group, c=3, scale=1, rot=0, z=-2):
    p = {"21": c, "22": 2, "24": z, "57": str(group), "121": 1}
    if scale != 1: p["32"] = scale
    if rot: p["6"] = rot
    obj(oid, x, y, **p)

def trigger(oid, x, y=0, **p):
    obj(oid, x, y, **p)
    stats["triggers"] += 1

def color(x, channel, rgb, duration=0.7):
    trigger(899, x, 0, **{"7":rgb[0], "8":rgb[1], "9":rgb[2], "10":duration, "23":channel})

def pulse(x, group, rgb):
    trigger(1006, x, 0, **{"7":rgb[0], "8":rgb[1], "9":rgb[2], "10":0.22,
        "45":0.08, "46":0.04, "47":0.18, "48":0, "51":group, "52":1})

def move(x, group, dx, dy, duration):
    trigger(901, x, 0, **{"28":dx, "29":dy, "10":duration, "30":2, "51":group})

def alpha(x, group, opacity, duration):
    trigger(1007, x, 0, **{"35":opacity, "10":duration, "51":group})

def rotate(x, group, degrees, duration):
    trigger(1346, x, 0, **{"68":degrees, "10":duration, "51":group})

def build_cube_intro():
    # 1x cube: ~0.43 s full jump (~134 editor units); patterns leave recovery time.
    xs = [1050, 1320, 1650, 1980, 2310, 2640, 2970, 3330]
    for i, x in enumerate(xs):
        spike(x, 30, 1 if i % 2 == 0 else 3, count=2 if i in (3, 6) else 1)
        stats["cube"] += 1
    # A clearly telegraphed yellow-orb arc, followed by a pink-orb choice.
    orb(36, 1500, 150, 3)
    orb(141, 1830, 180, 4)
    orb(36, 2460, 150, 3)
    # Landing runway and a pad that launches into the portal transition.
    block(2820, 60, 1.5, 0.45, 2, 3)
    obj(35, 3480, 30, **{"21":3})
    obj(13, 3900, 90)

def build_ball():
    # Ball section: broad lanes; alternating safe platforms give readable gravity swaps.
    obj(47, 4980, 90)
    for x, y in [(5340,180),(5820,480),(6300,180),(6780,480),(7260,180)]:
        block(x, y, 2.2, 0.45, 2, 3)
        deco(87, x+30, y+120, 501, 4, 0.85, 0)
    # Floor/ceiling hazards are separated from the landing surfaces.
    for x in (5580,6540,7500):
        spike(x,30,1,count=1)
    for x in (6060,7020):
        spike(x,600,3,upside=True,count=1)
    orb(84, 5580, 270, 3)
    orb(36, 7020, 330, 4)
    obj(12, 7860, 90)
    stats["ball"] += 1

def build_ship():
    obj(13, 8460, 90)
    # 1x ship corridor: wide central lane, staggered lips; never a full-height wall.
    for x in (9000, 9780, 10560, 11340):
        block(x, 135, 1.0, 1.8, 2, 3)
        block(x+330, 555, 1.0, 1.8, 2, 3)
        deco(85, x+90, 330, 601, 4, 0.9, 0)
    # Decorative blades sit outside the safe flight channel and are non-collidable.
    for x in range(8880, 11760, 240):
        deco(88, x, 760, 602, 3, 0.75, (x//240)*23)
    obj(111, 12000, 90)
    stats["ship"] += 1

def build_ufo():
    # UFO taps: one obstacle per jump window; alternating heights and generous recovery.
    for i, x in enumerate((12600, 13080, 13560, 14040, 14520, 15000)):
        if i % 2 == 0:
            spike(x,30,1,count=1)
            block(x+180, 150, 1.4, 0.4, 2, 3)
        else:
            spike(x,30,1,count=2)
        stats["ufo"] += 1
    orb(36, 12840, 210, 3)
    orb(141, 13800, 240, 4)
    orb(36, 14760, 210, 3)
    obj(660, 15480, 90)
    # Safe entry buffer into wave corridor.
    stats["ufo"] += 1

def build_wave():
    # Wave corridor uses broad 300-unit vertical clearance, with alternating diagonal gates.
    # No moving hazards cross the flight path.
    for i, x in enumerate(range(16080, 18120, 360)):
        if i % 2 == 0:
            spike(x, 30, 1, count=2)
            spike(x+150, 420, 3, upside=True, count=2)
        else:
            spike(x, 420, 3, upside=True, count=2)
            spike(x+150, 30, 1, count=2)
    obj(12, 18480, 90)
    stats["wave"] += 1

def build_final_cube():
    # Return to cube. Rhythmic but physically conservative: single spikes and paired bursts.
    patterns = [(19080,1),(19410,1),(19740,2),(20220,1),(20550,2),(21030,1),(21360,1),(21690,2)]
    for x, n in patterns:
        spike(x,30,1,count=n)
        stats["cube"] += 1
    orb(36, 19980, 180, 3)
    obj(140, 20790, 30, **{"21":4})
    # Final clean runway.
    block(21990,60,2.0,0.5,2,3)
    trigger(34, 22620, 90)

def build_visuals():
    # A coherent industrial-neon world: reactor rings, gear stacks, framed skyline.
    chapters = [
        (900,3900,301,(20,160,230),(7,12,30)),
        (4980,7860,307,(90,220,190),(6,25,32)),
        (8460,12000,313,(255,145,55),(28,14,24)),
        (12600,15480,319,(185,85,255),(22,8,36)),
        (16080,18480,325,(55,185,255),(5,12,32)),
        (19080,22620,331,(255,85,115),(32,8,22)),
    ]
    for a,b,g,rgb,bg in chapters:
        color(a,1000,bg,0.1)
        color(a,1001,(max(0,bg[0]+12),max(0,bg[1]+12),max(0,bg[2]+18)),0.1)
        color(a,1002,rgb,0.4)
        # Repeated structural bays, with layered non-collidable geometry.
        for j,x in enumerate(range(a+90,b-90,180)):
            group=g+(j%4)
            deco(85 if j%3==0 else 86,x,720,group,4,0.8+(j%3)*0.15,(j*17)%360,-2)
            deco(53,x+60,560,group,3,0.8+(j%2)*0.25,45,-2)
            deco(50,x+120,850,group,4,0.55,None,-2)
            block(x,960,1.35,0.12,2,3,-2,group,False)
            block(x+120,780,0.12,1.6,2,3,-2,group,False)
            if j%2==0:
                deco(18,x+90,1080,group,3,0.75,180,-2)
            if j%4==0:
                pulse(x+30,group,rgb)
        # Big landmarks, kept well above the gameplay lane.
        for k,x in enumerate((a+300,(a+b)//2,b-300)):
            deco(394,x,1120,g+(k%4),4,1.35,0,-2)
            deco(51,x+90,930,g+(k%4),3,1.8,45,-2)
    # Accent transitions and short screen shake hits on section boundaries.
    for x in (3900,7860,8460,12000,15480,18480,19080):
        trigger(1520,x,0,**{"10":0.18,"51":0})
    # A few animated decoration groups: controlled motion stays far from the player.
    for i,x in enumerate((2100,6300,10200,14280,17400,20820)):
        g=701+i
        deco(85,x,1040,g,4,1.0,0,-2)
        move(x+90,g,0,18,0.65)
        rotate(x+180,g,90,0.8)
        alpha(x+240,g,0.65,0.45)
    # Trigger variety: group toggles/spawns on safe decorative-only groups.
    for i,x in enumerate((3000,7200,11160,15000,17880,21600)):
        group=760+i
        deco(53,x,1180,group,4,1.1,45,-2)
        trigger(1049,x+60,0,**{"51":group,"56":0})
        trigger(1268,x+120,0,**{"51":group,"63":0})
    # Color and pulse accents on the main object channel.
    for x, rgb in ((3900,(70,210,255)),(7860,(100,255,210)),(12000,(255,170,75)),
                   (15480,(210,110,255)),(18480,(70,210,255)),(19080,(255,90,125))):
        color(x,1002,rgb,0.65)

def main():
    build_cube_intro()
    build_ball()
    build_ship()
    build_ufo()
    build_wave()
    build_final_cube()
    build_visuals()
    header=("kS38,"
      "1_8_2_12_3_24_6_1000|"
      "1_0_2_220_3_255_6_1001|"
      "1_255_2_45_3_155_6_1002|"
      "1_255_2_50_3_150_6_1009|"
      "1_245_2_250_3_255_6_1004,;")
    raw=header+"".join(objects)
    encoded=base64.urlsafe_b64encode(gzip.compress(raw.encode(),mtime=0)).decode()
    level={"k2":"NEON FORGE",
      "k3":base64.urlsafe_b64encode(b"Industrial neon. Six gameplay chapters.").decode(),
      "k4":encoded,"k5":"Koti","k7":4,"k8":0,"k16":1,"k21":2,"k23":3,
      "k50":40,"kCEK":4}
    OUT.parent.mkdir(parents=True,exist_ok=True)
    with OUT.open("wb") as f: plistlib.dump(level,f,fmt=plistlib.FMT_XML,sort_keys=False)
    print(f"Built {OUT}: {len(objects)} objects; {stats}")

if __name__=="__main__":
    main()
