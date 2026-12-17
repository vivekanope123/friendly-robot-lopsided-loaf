"""A flour-dusted robot presents a hilariously lopsided sourdough.

Stdlib-only renderer (the grader image has no PIL): every shape is
drawn into a bytearray with a one-pixel soft edge, then encoded as
a PNG with zlib + struct. Gate: 1024x1024, at most 1 MiB.
"""

import math
import os
import struct
import zlib

W = H = 1024
PIX = bytearray(W * H * 3)


def mix(dst, src, amount):
    return tuple(round(a + (b - a) * amount) for a, b in zip(dst, src))


def paint(x, y, colour, alpha=1.0):
    if 0 <= x < W and 0 <= y < H and alpha > 0:
        i = (y * W + x) * 3
        keep = 1.0 - alpha
        PIX[i] = round(PIX[i] * keep + colour[0] * alpha)
        PIX[i + 1] = round(PIX[i + 1] * keep + colour[1] * alpha)
        PIX[i + 2] = round(PIX[i + 2] * keep + colour[2] * alpha)


def coverage(distance):
    return max(0.0, min(1.0, 0.75 - distance))


def ellipse(cx, cy, rx, ry, colour, alpha=1.0):
    for y in range(max(0, int(cy - ry - 2)), min(H, int(cy + ry + 3))):
        dy = (y - cy) / ry
        for x in range(max(0, int(cx - rx - 2)), min(W, int(cx + rx + 3))):
            dx = (x - cx) / rx
            d = (math.hypot(dx, dy) - 1.0) * min(rx, ry)
            paint(x, y, colour, alpha * coverage(d))


def disc(cx, cy, r, colour, alpha=1.0):
    ellipse(cx, cy, r, r, colour, alpha)


def rounded(x0, y0, x1, y1, rad, colour, alpha=1.0):
    for y in range(max(0, int(y0 - 2)), min(H, int(y1 + 3))):
        qy = max(y0 + rad - y, y - (y1 - rad), 0.0)
        for x in range(max(0, int(x0 - 2)), min(W, int(x1 + 3))):
            qx = max(x0 + rad - x, x - (x1 - rad), 0.0)
            paint(x, y, colour, alpha * coverage(math.hypot(qx, qy) - rad))


def capsule(x0, y0, x1, y1, width, colour, alpha=1.0):
    pad = width / 2 + 2
    vx, vy = x1 - x0, y1 - y0
    length2 = vx * vx + vy * vy or 1.0
    for y in range(max(0, int(min(y0, y1) - pad)), min(H, int(max(y0, y1) + pad + 1))):
        for x in range(max(0, int(min(x0, x1) - pad)), min(W, int(max(x0, x1) + pad + 1))):
            t = max(0.0, min(1.0, ((x - x0) * vx + (y - y0) * vy) / length2))
            d = math.hypot(x - (x0 + t * vx), y - (y0 + t * vy)) - width / 2
            paint(x, y, colour, alpha * coverage(d))


def polygon(points, colour, alpha=1.0):
    ys = [p[1] for p in points]
    for y in range(max(0, int(min(ys))), min(H, int(max(ys)) + 1)):
        crossings = []
        for (ax, ay), (bx, by) in zip(points, points[1:] + points[:1]):
            if (ay <= y < by) or (by <= y < ay):
                crossings.append(ax + (y - ay) * (bx - ax) / (by - ay))
        crossings.sort()
        for left, right in zip(crossings[::2], crossings[1::2]):
            for x in range(max(0, int(left)), min(W, int(right) + 1)):
                paint(x, y, colour, alpha)


def backdrop():
    top, bottom = (255, 226, 183), (244, 178, 128)
    for y in range(H):
        row = mix(top, bottom, y / H)
        PIX[y * W * 3:(y + 1) * W * 3] = bytes(row) * W
    # Arched morning window behind the hero, kept deliberately plain.
    rounded(238, 92, 800, 700, 210, (255, 244, 214))
    rounded(266, 120, 772, 676, 186, (183, 222, 225))
    disc(688, 224, 46, (255, 205, 105))
    rounded(238, 664, 800, 706, 18, (255, 244, 214))
    capsule(519, 128, 519, 668, 14, (255, 244, 214))
    capsule(274, 410, 764, 410, 14, (255, 244, 214))
    # Counter the robot stands behind.
    polygon([(0, 790), (1024, 762), (1024, 1024), (0, 1024)], (146, 86, 55))
    polygon([(0, 790), (1024, 762), (1024, 806), (0, 838)], (184, 116, 72))
    for x in range(60, 1024, 150):
        capsule(x, 850, x - 26, 1010, 5, (128, 72, 44), 0.55)


def oven_and_bag():
    # Small oven at the right edge: context, not a second subject.
    rounded(838, 468, 1006, 786, 34, (94, 82, 88))
    rounded(866, 540, 978, 700, 24, (52, 42, 48))
    rounded(880, 560, 964, 682, 18, (238, 128, 52))
    ellipse(922, 648, 38, 24, (255, 190, 82))
    for i, x in enumerate(range(868, 980, 28)):
        disc(x, 508, 11, (232, 220, 205) if i % 2 else (214, 96, 70))
    # The defeated flour bag, tipped over at lower left.
    polygon([(74, 742), (218, 716), (248, 842), (96, 866)], (238, 226, 200))
    polygon([(74, 742), (218, 716), (228, 762), (88, 786)], (205, 160, 105))
    ellipse(150, 792, 42, 30, (255, 252, 244))
    capsule(150, 816, 150, 770, 6, (205, 160, 105))
    for dy in (0, 14, 28):
        capsule(150, 778 + dy, 128, 764 + dy, 7, (205, 160, 105))
        capsule(150, 778 + dy, 172, 764 + dy, 7, (205, 160, 105))
    ellipse(286, 858, 118, 26, (255, 250, 238))
    ellipse(392, 878, 74, 18, (255, 252, 244), 0.85)
    for x, y, r in [(258, 826, 9), (330, 838, 7), (438, 862, 6), (196, 884, 8)]:
        disc(x, y, r, (255, 255, 250), 0.9)


def robot():
    teal, dark_teal = (72, 168, 170), (43, 118, 128)
    # Torso and apron first; the loaf will overlap the front.
    polygon([(318, 548), (548, 548), (596, 830), (272, 830)], teal)
    polygon([(352, 570), (516, 570), (552, 826), (318, 826)], (250, 240, 220))
    capsule(374, 572, 410, 500, 17, (250, 240, 220))
    capsule(494, 572, 458, 500, 17, (250, 240, 220))
    rounded(392, 716, 482, 792, 18, (238, 222, 194))
    capsule(392, 742, 482, 742, 7, (205, 160, 105))
    disc(437, 650, 17, (238, 128, 84))  # one proud apron button
    # Arms reaching forward to cradle the loaf from underneath.
    capsule(330, 600, 470, 716, 58, dark_teal)
    capsule(542, 600, 700, 726, 58, dark_teal)
    capsule(330, 600, 470, 716, 38, teal)
    capsule(542, 600, 700, 726, 38, teal)
    # Head: rounded enamel shell, dark face screen, ear dials.
    rounded(282, 238, 588, 542, 92, dark_teal)
    rounded(298, 252, 572, 528, 82, teal)
    rounded(330, 300, 540, 492, 66, (35, 48, 68))
    disc(282, 392, 38, (238, 128, 84))
    disc(588, 392, 38, (238, 128, 84))
    disc(282, 392, 17, (255, 205, 105))
    disc(588, 392, 17, (255, 205, 105))
    # Eyes glance down-right at the loaf; one lid droops with effort.
    ellipse(402, 386, 42, 52, (255, 248, 230))
    ellipse(492, 386, 42, 52, (255, 248, 230))
    disc(416, 404, 21, (38, 42, 58))
    disc(506, 404, 21, (38, 42, 58))
    disc(423, 396, 7, (255, 255, 255))
    disc(513, 396, 7, (255, 255, 255))
    polygon([(356, 338), (450, 330), (448, 366), (360, 372)], (35, 48, 68))
    capsule(362, 352, 446, 344, 9, (255, 205, 105))
    capsule(458, 340, 528, 330, 10, (255, 205, 105))
    # Small open smile and hot cheeks: earnest, not smug.
    for t in range(21):
        a = math.pi * (0.12 + 0.76 * t / 20)
        disc(447 + 34 * math.cos(a), 438 + 24 * math.sin(a), 7, (255, 214, 140))
    ellipse(362, 448, 27, 15, (244, 140, 130), 0.75)
    ellipse(532, 448, 27, 15, (244, 140, 130), 0.75)
    # Crooked chef hat, sliding toward the heavy side of the loaf.
    polygon([(338, 268), (520, 226), (538, 282), (356, 322)], (255, 252, 244))
    disc(372, 226, 62, (255, 252, 244))
    disc(452, 196, 76, (255, 254, 248))
    disc(528, 222, 56, (255, 252, 244))
    capsule(356, 300, 534, 258, 10, (226, 214, 196))
    # Antenna poking out from under the hat, bulb lit with pride.
    capsule(560, 262, 606, 196, 11, dark_teal)
    disc(612, 188, 19, (255, 190, 82))
    disc(612, 188, 30, (255, 190, 82), 0.25)
    # Flour dust: cap on the shell, smears on apron and cheek.
    ellipse(348, 286, 58, 24, (255, 255, 250), 0.92)
    ellipse(540, 500, 44, 20, (255, 255, 250), 0.8)
    for x, y, r in [(382, 640, 22), (500, 690, 16), (430, 780, 19),
                    (330, 470, 13), (556, 330, 11), (368, 758, 12)]:
        disc(x, y, r, (255, 255, 250), 0.82)


def loaf():
    # The joke: a modest left rise, then one enormous drooping bulge.
    ellipse(598, 700, 252, 100, (122, 66, 34))          # baked shadow side
    ellipse(556, 656, 192, 96, (196, 118, 58))          # main crust
    ellipse(446, 596, 96, 84, (214, 140, 72))           # small proud rise
    ellipse(730, 688, 136, 118, (205, 126, 60))         # the great sag
    ellipse(768, 764, 80, 62, (190, 110, 52))           # droop over the hand
    ellipse(552, 622, 158, 62, (228, 162, 88))          # toasted crown
    ellipse(726, 642, 100, 58, (222, 150, 80))
    ellipse(446, 564, 68, 42, (236, 176, 102))
    # A crisp "ear" on the little rise, flopped flat on the sag.
    capsule(398, 548, 478, 528, 20, (170, 94, 44))
    capsule(398, 548, 478, 528, 9, (244, 190, 116))
    capsule(668, 612, 764, 640, 18, (170, 94, 44))
    # Pale scored slashes, short and wide, leaning with the collapse.
    for x, y, lean in [(438, 600, 24), (534, 612, 28), (632, 628, 30),
                       (724, 676, 26)]:
        capsule(x - lean, y + 12, x + lean, y - 12, 24, (246, 214, 166))
        capsule(x - lean, y + 12, x + lean, y - 12, 10, (255, 238, 200))
    # Flour dusting and a few darker toast freckles.
    for x, y, r in [(486, 560, 26), (640, 566, 20), (560, 630, 15),
                    (742, 596, 17), (420, 632, 13)]:
        ellipse(x, y, r, r * 0.55, (255, 246, 226), 0.75)
    for x, y in [(508, 664), (676, 706), (596, 700), (788, 664), (452, 660)]:
        disc(x, y, 7, (146, 80, 40), 0.8)
    # Mitten hands gripping under the board-less loaf.
    ellipse(478, 730, 46, 34, (43, 118, 128))
    ellipse(706, 782, 48, 36, (43, 118, 128))
    for dx in (-24, 0, 24):
        capsule(478 + dx, 712, 478 + dx, 742, 13, (72, 168, 170))
        capsule(706 + dx, 764, 706 + dx, 794, 13, (72, 168, 170))
    # Steam curls and two sparkles sell "fresh from the oven".
    for cx, cy, flip in [(392, 548, 1), (612, 566, -1), (826, 596, 1)]:
        pts = [(cx + flip * 18 * math.sin(t / 8), cy - t * 3) for t in range(17)]
        for a, b in zip(pts, pts[1:]):
            capsule(a[0], a[1], b[0], b[1], 8, (255, 255, 252), 0.5)
    for cx, cy in [(300, 150), (806, 300), (872, 410)]:
        capsule(cx - 20, cy, cx + 20, cy, 7, (255, 214, 120))
        capsule(cx, cy - 20, cx, cy + 20, 7, (255, 214, 120))


def encode_png(path):
    raw = b"".join(b"\x00" + bytes(PIX[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))

    def chunk(tag, data):
        body = tag + data
        return struct.pack(">I", len(data)) + body + struct.pack(
            ">I", zlib.crc32(body) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    assert len(png) <= 1048576, len(png)
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


def main():
    backdrop()
    oven_and_bag()
    robot()
    loaf()
    folder = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(folder, exist_ok=True)
    size = encode_png(os.path.join(folder, "entry.png"))
    print(f"entry.png 1024x1024 {size} bytes")


if __name__ == "__main__":
    main()
