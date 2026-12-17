"""Draws Firma's icon (an Ionic column with an F, inside an orange ring) at every size the app needs.

Run from the app folder:  python3 tools/make_icons.py
Everything is drawn from shapes (no fonts or images), 8x larger than needed and then shrunk,
so the edges come out smooth. Colours are the family's shared theme colours (theme.css).
"""
import math, os
from PIL import Image, ImageDraw

BG = (11, 12, 14)          # --bg-base  #0B0C0E
INK = (242, 241, 238)      # --text-primary  #F2F1EE
ACCENT = (224, 138, 69)    # --accent  #E08A45

# The design is laid out on a 700 x 700 grid, centred at (350, 350).
def make(size, mode="full"):
    ss = 8                                   # draw 8x bigger, then shrink for smooth edges
    S = size * ss
    scale = {"full": 1.0, "maskable": 0.80, "small": 1.0}[mode] * S / 700
    img = Image.new("RGB", (S, S), BG)
    d = ImageDraw.Draw(img)
    small = mode == "small"
    dy = 12                                  # nudge the column down so it sits in the middle of the ring

    def P(x, y):
        return ((x - 350) * scale + S / 2, (y + dy - 350) * scale + S / 2)
    def rect(x0, y0, x1, y1, fill):
        a, b = P(x0, y0), P(x1, y1)
        d.rectangle([a, b], fill=fill)
    def poly(points, fill, outline=None, width=0):
        d.polygon([P(x, y) for x, y in points], fill=fill)
        if outline:
            d.line([P(x, y) for x, y in points + points[:1]], fill=outline, width=width, joint="curve")
    def circle(cx, cy, r, fill=None, outline=None, width=0):
        a, b = P(cx - r, cy - r), P(cx + r, cy + r)
        d.ellipse([a, b], fill=fill, outline=outline, width=width)

    # Ring
    ring_w = (22 if small else 10) * scale
    cx, cy = (S / 2, S / 2)
    r = 282 * scale
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=ACCENT, width=round(ring_w))

    # Capital: abacus slab, echinus band, neck band
    rect(226, 156, 474, 168, INK)
    rect(262, 175, 438, 191, INK)
    rect(300, 198, 400, 212, INK)

    # Volutes (the scrolls on each side)
    for vx, flip in ((262, 1), (438, -1)):
        vy = 214
        if small:
            circle(vx, vy, 40, fill=INK)
            continue
        circle(vx, vy, 41, fill=INK)
        circle(vx, vy, 33, fill=BG)
        pts, turns, r0, r1 = [], 2.3, 30, 6
        steps = 240
        for i in range(steps + 1):
            t = i / steps
            ang = -math.pi / 2 + flip * t * turns * 2 * math.pi
            rr = r0 + (r1 - r0) * t
            pts.append(P(vx + rr * math.cos(ang), vy + rr * math.sin(ang)))
        d.line(pts, fill=INK, width=round(7 * scale), joint="curve")
        circle(vx, vy, 6, fill=INK)

    # Shaft with fluting (dark grooves cut into a pale column)
    rect(290, 220, 410, 466, INK)
    grooves = 3 if small else 7
    gw = 14 if small else 5
    for i in range(1, grooves + 1):
        x = 290 + i * 120 / (grooves + 1)
        rect(x - gw / 2, 228, x + gw / 2, 458, BG)

    # The F, hand-drawn in a classical high-contrast style (thick stem, hairline arms, wedge serifs)
    if not small:
        F = [
            [(331, 289), (350, 289), (350, 399), (331, 399)],                 # stem
            [(318, 283), (386, 283), (386, 290), (318, 290)],                 # top arm
            [(380, 283), (387, 283), (387, 320), (383, 320)],                 # top-right wedge serif
            [(350, 336), (369, 336), (369, 341), (350, 341)],                 # middle arm
            [(366, 325), (371, 325), (371, 352), (366, 352)],                 # middle serif
            [(316, 398), (366, 398), (366, 405), (316, 405)],                 # foot serif
        ]
        # A dark panel cut into the column (like a carved plaque), so the F reads cleanly over the fluting
        a, b = P(302, 272), P(398, 417)
        d.rounded_rectangle([a, b], radius=6 * scale, fill=BG)
        for part in F:
            poly(part, INK)

    # Stepped base
    steps = [(282, 470, 418, 478), (270, 484, 430, 492), (254, 498, 446, 507), (234, 513, 466, 522)]
    if small:
        steps = [(270, 472, 430, 488), (240, 498, 460, 518)]
    for s in steps:
        rect(*s, INK)

    return img.resize((size, size), Image.LANCZOS)


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    icons = os.path.join(here, "..", "icons")
    make(512).save(os.path.join(icons, "icon-512.png"))
    make(192).save(os.path.join(icons, "icon-192.png"))
    make(180).save(os.path.join(icons, "apple-touch-icon.png"))
    make(512, "maskable").save(os.path.join(icons, "icon-maskable-512.png"))
    make(32, "small").save(os.path.join(icons, "favicon-32.png"))
    fav = make(64, "small")
    fav.save(os.path.join(here, "..", "favicon.ico"), sizes=[(16, 16), (32, 32)])
    make(1024).save(os.path.join(here, "icon-1024-preview.png"))
    print("icons written")
