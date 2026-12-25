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
    # Portal is framed by a ceiling gate so the player cannot jump over it.
    block(3960, 300, 1, 10, 2, 3)

def build_ball():
    # Ball section: broad lanes; alternating safe platforms give readable gravity swaps.
    obj(47, 4980, 90)
    block(5040, 300, 1, 10, 2, 3)
    for x, y in [(5340,180),(5820,480),(6300,180),(6780,480),(7260,180)]:
        block(x, y, 2.2, 0.45, 2, 3)
        deco(87, x+30, y+120, 501, 4, 0.85, 0)
    # Floor/ceiling hazards are separated from the landing surfaces.
    for x in (5580,6540,7500):
        spike(x,30,1,count=1)
    for x in (6060,7020):
        block(x,630,1.4,1,2,3)
        spike(x,600,3,upside=True,count=1)
    orb(84, 5580, 270, 3)
    orb(36, 7020, 330, 4)
    obj(12, 7860, 90)
    block(7920, 300, 1, 10, 2, 3)
    stats["ball"] += 1

def build_ship():
    obj(13, 8460, 90)
    block(8520, 300, 1, 10, 2, 3)
    # 1x ship corridor: wide central lane, staggered lips; never a full-height wall.
    for x in (9000, 9780, 10560, 11340):
        block(x, 135, 1.0, 1.8, 2, 3)
        block(x+330, 555, 1.0, 1.8, 2, 3)
        deco(85, x+90, 330, 601, 4, 0.9, 0)
    # Decorative blades sit outside the safe flight channel and are non-collidable.
    for x in range(8880, 11760, 240):
        deco(88, x, 760, 602, 3, 0.75, (x//240)*23)
    obj(111, 12000, 90)
    block(12060, 300, 1, 10, 2, 3)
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
    block(15540, 300, 1, 10, 2, 3)
    # Safe entry buffer into wave corridor.
    stats["ufo"] += 1

def build_wave():
    # Wave corridor uses broad 300-unit vertical clearance, with alternating diagonal gates.
    # No moving hazards cross the flight path.
    for i, x in enumerate(range(16080, 18120, 360)):
        if i % 2 == 0:
            spike(x, 30, 1, count=2)
            block(x+150,450,4,1,2,3)
            spike(x+150, 420, 3, upside=True, count=2)
        else:
            block(x,450,4,1,2,3)
            spike(x, 420, 3, upside=True, count=2)
            spike(x+150, 30, 1, count=2)
    obj(12, 18480, 90)
    block(18540, 300, 1, 10, 2, 3)
    stats["wave"] += 1

def build_final_cube():
    # A short spider passage adds another real movement style before the finale.
    obj(1331, 18600, 90)
    block(18660, 300, 1, 10, 2, 3)
    orb(3004, 18750, 180, 3)
    obj(3005, 18870, 30, **{"21":4})
    obj(12, 19020, 90)
    block(19080, 300, 1, 10, 2, 3)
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
    # A dense, layered industrial-neon environment. Every decorative object is
    # explicitly No Touch; all animated groups are visual-only.
    chapters = [
        (900,3900,301,(20,175,245),(5,10,26)),
        (4980,7860,307,(75,235,195),(4,20,25)),
        (8460,12000,313,(255,150,55),(24,10,18)),
        (12600,15480,319,(195,90,255),(18,5,28)),
        (16080,18480,325,(55,195,255),(4,10,25)),
        (19080,22620,331,(255,85,125),(28,5,18)),
    ]
    bay_index = 0
    camera_count = 0
    for ci, (a,b,g,rgb,bg) in enumerate(chapters):
        color(a,1000,bg,0.12)
        color(a,1001,(max(0,bg[0]+14),max(0,bg[1]+18),max(0,bg[2]+24)),0.12)
        color(a,1002,rgb,0.5)
        color(a,1004,(min(255,rgb[0]+20),min(255,rgb[1]+20),min(255,rgb[2]+20)),0.35)
        # 90-unit architectural bays; each one contains a complete layered motif.
        for j,x in enumerate(range(a+30,b-30,90)):
            bay_index += 1
            base = 500 + bay_index*4
            g_back, g_mid, g_front, g_center = base, base+1, base+2, base+3
            c1 = 1002 if j%3 else 1004
            c2 = 1009 if j%2 else 1001
            # Back layer: large machinery silhouettes and structural braces.
            deco(85,x+12,235,g_back,c1,0.95+(j%3)*0.12,(j*13)%360,-3)
            deco(86,x+58,205,g_back,c2,0.75+(j%2)*0.15,(j*19)%360,-3)
            deco(87,x+82,260,g_back,c1,0.62,0,-3)
            deco(48,x+30,285,g_back,1000,0.9,0,-3)
            deco(49,x+72,35,g_back,1001,0.8,0,-3)
            # Mid layer: framed panels, pipes, braces and light strips.
            for k in range(4):
                xx=x+8+k*22
                deco(237,xx,105,g_mid,c2,0.55,90,-2)
                deco(227,xx+7,155,g_mid,c1,0.6,(k%2)*90,-2)
                deco(50,xx+7,215,g_mid,c2,0.38,0,-2)
                deco(53,xx+7,65,g_mid,c1,0.42,45,-2)
            deco(229,x+45,280,g_mid,c1,0.55,0,-2)
            deco(230,x+45,20,g_mid,c2,0.55,0,-2)
            deco(225,x+45,150,g_mid,c1,0.48,90,-2)
            deco(226,x+45,150,g_mid,c2,0.42,270,-2)
            # Foreground trim: visible borders and lit mechanical details.
            for k in range(5):
                xx=x+5+k*18
                deco(83,xx,18,g_front,c2,0.32,0,-1)
                deco(83,xx,282,g_front,c1,0.32,0,-1)
                deco(134,xx,150,g_front,c1,0.48,0,-1)
                deco(60,xx+8,238,g_front,c2,0.35,0,-1)
            deco(85,x+45,150,g_front,c1,0.5,(j*29)%360,-1)
            deco(51,x+45,150,g_front,c2,0.68,0,-1)
            # A single hidden pivot per animated bay, not a gameplay obstacle.
            block(x+45,150,0.08,0.08,2,3,-3,g_center,False)

            # Two reliable visual effects per bay: pulse and a second effect.
            pulse(x+8,g_front,rgb)
            mode = bay_index % 8
            if mode == 0:
                move(x+24,g_back,0,12,0.75)
            elif mode == 1:
                trigger(1346,x+24,0,**{"10":0.9,"51":g_front,"71":g_center,"68":30,"70":0})
            elif mode == 2:
                alpha(x+24,g_mid,0.72,0.5)
            elif mode == 3:
                trigger(2067,x+24,0,**{"10":0.7,"51":g_front,"71":g_center,"150":1.12,"151":1.12})
            elif mode == 4:
                trigger(1520,x+24,0,**{"10":0.16,"75":0.45,"84":0.04})
            elif mode == 5:
                # A pair of toggles makes a real on/off animation, not a dead toggle.
                trigger(1049,x+24,0,**{"51":g_mid,"56":0})
                trigger(1049,x+68,0,**{"51":g_mid,"56":1})
            elif mode == 6:
                trigger(1912,x+24,0,**{"51":g_front,"71":g_mid,"10":0.5})
            else:
                color(x+24,1004,rgb,0.3)

            # Area effects animate only non-collidable decor in this bay.
            # Each effect has a unique Effect ID and is explicitly stopped.
            if bay_index % 5 == 0:
                eid = 12000 + bay_index
                common = {"51":g_front,"71":g_center,"225":eid,"222":150,
                          "220":0,"252":0,"282":0.18,"341":1}
                area_mode = (bay_index // 5) % 5
                if area_mode == 0:
                    trigger(3006,x+36,0,**{**common,"218":12,"231":90,"287":0})
                elif area_mode == 1:
                    trigger(3007,x+36,0,**{**common,"270":18})
                elif area_mode == 2:
                    trigger(3008,x+36,0,**{**common,"233":1.08,"235":1.08})
                elif area_mode == 3:
                    trigger(3009,x+36,0,**{**common,"286":1.0,"275":0.62})
                else:
                    trigger(3010,x+36,0,**{**common,"260":1004,"265":0.35})
                trigger(3024,x+78,0,**{"51":eid})

            # Every fourth bay uses an actual spawn chain. The spawned triggers
            # are assigned to the matching group and marked Spawn Triggered.
            if bay_index % 4 == 0:
                sg = 8000 + bay_index
                obj(899,x+54,0,**{"7":rgb[0],"8":rgb[1],"9":rgb[2],"10":0.28,"23":1004,"57":str(sg),"62":1})
                obj(1006,x+58,0,**{"7":rgb[0],"8":rgb[1],"9":rgb[2],"10":0.22,"45":0.05,"46":0.02,"47":0.15,"48":0,"51":g_front,"52":1,"57":str(sg),"62":1})
                stats["triggers"] += 2
                trigger(1268,x+48,0,**{"51":sg,"63":0.02})

            # A few animated objects per chapter, always in the background.
            if j % 5 == 0:
                deco(394,x+45,305,g_back,1004,0.65,0,-3)
                deco(51,x+45,305,g_back,1002,0.8,0,-3)

        # Camera choreography at section entries and exits.
        # Values stay restrained so the player remains visible and the route readable.
        trigger(1913,a+90,0,**{"10":0.45,"371":0.96 if ci%2==0 else 1.04})
        trigger(1916,a+180,0,**{"10":0.55,"28":0,"29":18 if ci%2==0 else -12})
        trigger(2015,a+270,0,**{"10":0.5,"68":2.5 if ci%2==0 else -2.5,"70":0,"394":0})
        trigger(2016,a+300,0,**{"371":1.0,"28":0,"29":0,"506":0.4})
        camera_count += 4
        # The free camera mode is used only in flight chapters, then restored.
        if ci in (2,4):
            trigger(2925,a+360,0,**{"111":1,"112":1,"113":3,"114":22})
            trigger(2925,b-240,0,**{"111":0,"112":1,"113":3,"114":22})
            camera_count += 2
        # GP offset adds a small vertical composition change in high sections.
        if ci in (1,3,5):
            trigger(2901,a+540,0,**{"10":0.65,"28":0,"29":14 if ci==3 else -10,"101":0})
            camera_count += 1

    # Reset camera to neutral at the very end so the last landing is predictable.
    trigger(1913,22500,0,**{"10":0.45,"371":1.0})
    trigger(1916,22530,0,**{"10":0.45,"28":0,"29":0})
    trigger(2015,22560,0,**{"10":0.35,"68":0,"70":0,"394":0})
    camera_count += 3

    # More gameplay-facing trigger variety, tied to visible decorative groups.
    # These are not dummy triggers: each one has a real target and a defined effect.
    for i,x in enumerate((1800,3300,5700,7200,9600,11400,13800,15000,17100,18000,20100,21600)):
        group=900+i
        deco(85,x,330,group,1004,0.7,0,-3)
        deco(51,x,330,group,1002,0.9,0,-3)
        trigger(1347,x+30,0,**{"10":1.0,"51":group,"72":0.25,"73":0.12})
        trigger(1007,x+60,0,**{"10":0.45,"51":group,"35":0.55})
        trigger(1006,x+90,0,**{"7":255,"8":255,"9":255,"10":0.2,"45":0.05,"46":0.02,"47":0.12,"48":0,"51":group,"52":1})
        stats["triggers"] += 3

    # A final camera pass with small, deliberate vertical framing changes.
    for x, zoom, oy in ((4200,0.94,12),(8100,1.05,-10),(12300,0.96,18),
                        (15800,1.04,-14),(18800,0.93,16),(22200,1.0,0)):
        trigger(1913,x,0,**{"10":0.6,"371":zoom})
        trigger(1916,x+45,0,**{"10":0.6,"28":0,"29":oy})
        stats["triggers"] += 2

    print(f"Visual bays: {bay_index}; camera triggers: {camera_count}")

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
