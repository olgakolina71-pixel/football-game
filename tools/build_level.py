#!/usr/bin/env python3
"""Build VOLTAGE RIOT from a clean slate: readable four-part GD 2.2 level."""\n# Fresh rebuild; previous AURORA layout is not reused.
from __future__ import annotations
import base64, gzip, plistlib
from pathlib import Path

OUT = Path("dist/VOLTAGE_RIOT.gmd")
objects: list[str] = []
pulse_count = 0

def obj(oid: int, x: float, y: float, **props: object) -> None:
    fields = {"1": oid, "2": round(x, 2), "3": round(y, 2)}
    fields.update({str(k): v for k, v in props.items()})
    objects.append(",".join(f"{k},{v}" for k, v in sorted(fields.items(), key=lambda p: int(p[0]))) + ";")

def block(x, y, sx=1, sy=1, color=1, secondary=2, z=0, group=None, solid=True):
    p = {"21": color, "22": secondary, "24": z}
    if sx != 1: p["128"] = sx
    if sy != 1: p["129"] = sy
    if group is not None: p["57"] = str(group)
    if not solid: p["121"] = 1
    obj(1, x, y, **p)

def spike(x, y=30, color=1, rot=None):
    p = {"21": color, "22": 2}
    if rot is not None: p["6"] = rot
    obj(8, x, y, **p)

def orb(oid, x, y, color=3):
    obj(oid, x, y, **{"21": color, "24": 1})

def deco(oid, x, y, group, color=3, scale=1, rot=None, z=-1):
    p = {"21": color, "24": z, "57": str(group), "121": 1}
    if scale != 1: p["32"] = scale
    if rot is not None: p["6"] = rot
    obj(oid, x, y, **p)

def pulse(x, group, rgb):
    global pulse_count
    obj(1006, x, 0, **{
        "7": rgb[0], "8": rgb[1], "9": rgb[2],
        "45": 0.12, "46": 0.06, "47": 0.28,
        "48": 0, "51": group, "52": 1
    })
    pulse_count += 1

def color_change(x, channel, rgb, duration=1.2):
    obj(899, x, 0, **{"7":rgb[0], "8":rgb[1], "9":rgb[2], "10":duration, "23":channel})

def chapter_deco(a, b, base_group, palette):
    # Six independently pulsing motif groups per chapter.
    for j, x in enumerate(range(a + 120, b - 80, 180)):
        g = base_group + (j % 6)
        height = 330 + (j % 4) * 55
        deco(53, x, height, g, 3, 0.9 + (j % 3)*0.18, 45, 1)
        if j % 2 == 0:
            deco(50, x + 60, height + 90, g, 4, 0.8, None, -1)
        deco(18, x + 105, height - 45, g, 2, 0.65, 180 if j % 3 == 0 else 0, -1)
        # Background frame made from explicitly non-collidable pieces.
        block(x, 720, 1.4, 0.12, 2, 3, -2, g, False)
        block(x + 120, 600, 0.12, 2.1, 2, 3, -2, g, False)
    # Large chapter landmarks, far above the play lane.
    for k, x in enumerate((a + 240, (a + b)//2, b - 240)):
        g = base_group + (k % 6)
        deco(51, x, 820, g, 4, 2.0, None, -2)
        deco(53, x + 90, 690, g, 3, 1.5, 45, -2)

def build():
    # Four gameplay chapters over roughly 58-62 seconds at normal speed.
    # No custom collision objects are placed in the first 900 units.
    # CHAPTER 1 — CUBE: clear jump phrases, with deliberate rests.
    for x in (1080, 1440, 1800, 2220, 2580, 2940, 3360, 3720):
        spike(x, 30, 1)
    spike(1860, 30, 1)
    spike(3000, 30, 1); spike(3030, 30, 1)
    # Raised platform beats and visible orb routes.
    block(2460, 75, 2.0, 0.5, 2, 3, 0)
    spike(2460, 120, 2)
    orb(36, 2100, 150, 3)
    orb(36, 3180, 150, 4)
    obj(35, 3540, 30, **{"21":3})
    # First transition: ship portal, with clear lead-in and no obstacle at portal.
    obj(13, 4320, 90)
    # CHAPTER 2 — SHIP: broad, readable flight corridor.
    # Corridor is open in the middle; alternating upper/lower barriers create steering.
    for x in (5100, 6300, 7500):
        block(x, 90, 1.0, 2.0, 2, 3, 0)
    for x in (5700, 6900, 8100):
        block(x, 570, 1.0, 2.0, 2, 3, 0)
    # Extra stepped shapes, leaving a generous central flight lane.
    block(5400, 150, 0.65, 1.0, 1, 2, 0)
    block(6600, 510, 0.65, 1.0, 1, 2, 0)
    block(7800, 150, 0.65, 1.0, 1, 2, 0)
    obj(111, 8520, 90)  # UFO portal
    # CHAPTER 3 — UFO: tap rhythms and platforms with alternating heights.
    for x in (9060, 10140, 11220):
        spike(x, 30, 1)
        block(x + 300, 105, 1.2, 0.35, 2, 3, 0)
        spike(x + 300, 150, 2)
    for x in (9540, 10620):
        spike(x, 30, 1); spike(x + 30, 30, 1)
    orb(36, 9780, 240, 4)
    orb(36, 10920, 240, 3)
    obj(12, 12000, 90)
    # CHAPTER 4 — CUBE FINALE: varied rhythms, platform hops, and a clean finish.
    final_phrases = [
        (12600, 1), (13020, 2), (13620, 1), (13980, 1),
        (14520, 2), (15120, 1), (15480, 3), (16200, 1),
        (16620, 2), (17220, 1), (17640, 1)
    ]
    for x, count in final_phrases:
        for n in range(count):
            spike(x + n*30, 30, 1 if (x//300)%2 else 2)
    # Alternate high/low platforms to make the finale feel composed, not random.
    for x, y in ((13320,75),(14820,135),(15900,75),(16980,135)):
        block(x, y, 1.6, 0.45, 2, 3, 0)
        spike(x + 30, y + 45, 1)
    orb(36, 14220, 180, 4)
    orb(36, 16020, 180, 3)
    obj(34, 18120, 90)  # end trigger

    # Background palette progression: dark base, then four distinct color moods.
    color_change(900, 1000, (14, 8, 36), 0.1)
    color_change(4200, 1000, (5, 22, 48), 1.4)
    color_change(8400, 1000, (28, 8, 42), 1.4)
    color_change(12000, 1000, (42, 10, 26), 1.4)
    # Ground and line follow the current chapter palette.
    color_change(900, 1001, (20, 16, 48), 0.1)
    color_change(4200, 1001, (8, 38, 58), 1.4)
    color_change(8400, 1001, (42, 14, 58), 1.4)
    color_change(12000, 1001, (62, 18, 38), 1.4)
    color_change(900, 1002, (70, 42, 120), 0.1)
    color_change(4200, 1002, (35, 150, 210), 1.4)
    color_change(8400, 1002, (190, 65, 220), 1.4)
    color_change(12000, 1002, (255, 105, 75), 1.4)

    # Four themed backgrounds; all decorative blocks explicitly have No Touch.
    chapter_deco(900, 4200, 301, (35,150,210))
    chapter_deco(4200, 8400, 307, (35,220,190))
    chapter_deco(8400, 12000, 313, (190,65,220))
    chapter_deco(12000, 18000, 319, (255,105,75))

    # 204 real pulse triggers, distributed rhythmically across the four chapters.
    # Each chapter uses six groups, so each group pulses about once per 1.5 seconds.
    palettes = [(35,150,210),(35,220,190),(190,65,220),(255,105,75)]
    ranges = [(900,4200,301),(4200,8400,307),(8400,12000,313),(12000,18000,319)]
    for a,b,base in ranges:
        count = 51
        for i in range(count):
            x = a + 90 + i * ((b-a-180)/(count-1))
            group = base + (i % 6)
            rgb = palettes[ranges.index((a,b,base))]
            pulse(x, group, rgb)

    # One final landmark after the last gameplay beat.
    deco(51, 18420, 420, 325, 4, 2.4, None, -2)
    deco(53, 18420, 420, 326, 3, 1.7, 45, -2)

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
      "k2":"VOLTAGE RIOT",
      "k3":base64.urlsafe_b64encode(b"Four acts. One neon riot. Medium difficulty.").decode(),
      "k4":encoded,"k5":"Koti","k7":4,"k8":0,"k16":1,"k21":2,"k23":3,
      "k50":40,"kCEK":4
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("wb") as f:
        plistlib.dump(level, f, fmt=plistlib.FMT_XML, sort_keys=False)
    print(f"Built {OUT}: {len(objects)} objects, {pulse_count} pulse triggers, 4 gameplay chapters")

if __name__ == "__main__":
    build()
