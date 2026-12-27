"""A pixel panorama of Fird above the Satpura road. Each project gets a star."""

import math
import random
import struct
import zlib

W, H = 480, 144


def mix(a, b, fraction):
    channels = zip(bytes.fromhex(a), bytes.fromhex(b))
    return bytes(round(x + (y - x) * fraction) for x, y in channels).hex()


def png(rows, scale=3):
    """Encode the small RGB grid with nearest-neighbor scaling."""
    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data)))

    header = struct.pack(">IIBBBBB", W * scale, H * scale, 8, 2, 0, 0, 0)
    lines = [(b"\0" + bytes.fromhex("".join(c * scale for c in row))) * scale
             for row in rows]
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
            + chunk(b"IDAT", zlib.compress(b"".join(lines), 9)) + chunk(b"IEND", b""))


# Hand-lettered glyphs, one bit per pixel.
TITLE = {
    "H": [99, 99, 99, 99, 127, 127, 99, 99, 99, 99],
    "a": [0, 0, 0, 30, 3, 31, 51, 51, 51, 31],
    "r": [0, 0, 0, 27, 31, 24, 24, 24, 24, 24],
    "s": [0, 0, 0, 31, 48, 48, 30, 3, 3, 62],
    "h": [48, 48, 48, 62, 51, 51, 51, 51, 51, 51],
    " ": [0],
    "P": [126, 99, 99, 99, 99, 126, 96, 96, 96, 96],
    "t": [0, 12, 12, 31, 12, 12, 12, 12, 12, 7],
    "k": [48, 48, 48, 51, 54, 60, 56, 60, 54, 51],
}
SMALL = {
    "B": [14, 9, 14, 9, 14], "H": [9, 9, 15, 9, 9], "I": [7, 2, 2, 2, 7],
    "L": [8, 8, 8, 8, 15], "A": [6, 9, 15, 9, 9], "N": [9, 13, 15, 11, 9],
    "D": [14, 9, 9, 9, 14], " ": [0], "/": [1, 1, 2, 4, 4],
}

FIRD = """
                 gggg
                gywwyg
                gyyysg
              dddddssg
           dddbbbbbddd
         ddbbbbbbttttbd
        dbbbbbbtttttttbd
       dbbbbbbtttttttttbd
      dbbbbttttttttttttbd
      dbtttttttttgggtttbd
     dbbbbbbbbbbgwwygbbbbd
     dbbbbbbbbbbgyysgtttbd
     ddddttttttttgggdddddd
     dmmddddddddddddmmmmd
     dmmaaaaaaaaaaaaaammd
     dmmaaddaaaaaaaddaaad
     dmmaaaaaaaaaaaaaaamd
 ddd dmmadddaaaaaaadddamd
dwwwddmmadwdaaaaaaadwdamd
dwwwwdmmaAddaaaaaaaAddamd
dlwwldmmaaaaaaaaaaaaaaamd
 dlllgdmpppaaadaadaaappmd
  dgggdmaaaaaaaddaaaaaamd
   dmmdbmaaaaaaaaaaaaambd
    dmdbmaaawwwwwwaaambdmd
     ddbmawwwwwwwwwambdmmmd
      dbmwwwwwwwwwwlmbdmgsgd
      ddbllwwwwwwllmbddgwwld
       ddbmlllllllmbd  dwwld
        ddbbmmmmmbbd    ddd
         dddddddddd
        dbbbbd dbbbbd
        dwwwld dwwwld
        dlllld dlllld
         dddd   dddd
""".strip("\n")
PALETTE = dict(d="10162f", b="16435a", t="216179", m="26ae9c", a="67ebc4",
               A="28506a", p="ff8784", g="ec952f", y="ffcf49", s="c87337",
               w="fff5db", l="b6cfce")


def render(project_ids):
    rng = random.Random(241104)
    pixels = []
    for y in range(H):
        level = min(y / 103, 1)
        base = mix("101632", "635196", level)
        sunset = mix("412f72", "ff9279", level)
        pixels.append([mix(base, sunset, level * math.exp(-((x - 334) / 134)**2))
                       for x in range(W)])

    def box(x, y, w, h, color):
        left, right = max(0, x), min(W, x + w)
        if left < right:
            for j in range(max(0, y), min(H, y + h)):
                pixels[j][left:right] = [color] * (right - left)

    def label(text, alphabet, x, y, scale, color):
        for letter in text:
            rows = alphabet[letter]
            width = max(rows).bit_length() or 3
            for j, bits in enumerate(rows):
                for i in range(width):
                    if bits & (1 << (width - i - 1)):
                        box(x + i*scale, y + j*scale, scale, scale, color)
            x += (width + (1 if scale == 3 else 2)) * scale

    # Last light above the valley.
    for dy in range(-25, 26):
        half = int(math.sqrt(25**2 - dy**2))
        if dy < 6 or dy % 5:
            box(334 - half, 70 + dy, 2*half + 1, 1, mix("fff6bc", "ff9870", (dy+25)/50))
    for x, y, length in [(282, 64, 36), (308, 73, 29), (348, 61, 46),
                         (265, 82, 30), (362, 40, 31), (292, 77, 36)]:
        for i in range(9):
            box(x+rng.randrange(length), y-rng.randrange(4), rng.randrange(3, 18),
                1, "ffad86" if y > 55 else "a66b91")
    for x, y in [(286, 48), (294, 52), (301, 44)]:
        box(x, y, 2, 1, "302854")
        box(x+2, y+1, 1, 1, "302854")
        box(x+3, y, 2, 1, "302854")

    def pine(x, y, height, color):
        box(x, y-height, 1, height, color)
        for i in range(2, height-2):
            r = int((i % max(3, height//5) + i*0.68) * 0.28)
            box(x-r, y-height+i, 2*r+1, 1, color)

    def ridge(points, color, trees=0):
        for (x0, y0), (x1, y1) in zip(points, points[1:]):
            for x in range(x0, x1):
                y = round(y0 + (y1-y0)*(x-x0)/(x1-x0) + math.sin(x/3) + rng.uniform(-1, 1))
                box(x, y, 1, H, color)
                if trees and rng.random() < 0.33:
                    pine(x, y+2, rng.randint(4, trees), color)

    ridge([(0,90), (100,112), (185,103), (232,89), (248,94), (276,74),
           (296,86), (311,81), (336,94), (372,68), (389,76), (410,58), (480,72)], "864e83")
    ridge([(0,98), (140,115), (220,104), (269,90), (294,99), (320,91),
           (339,98), (390,74), (480,81)], "543e77", 6)
    ridge([(0,104), (80,121), (150,116), (204,121), (255,103), (277,99),
           (328,110), (380,95), (480,70)], "302d60", 9)
    for _ in range(46):
        box(rng.randrange(218, 375), rng.randrange(104, 115), rng.randint(1, 3), 1, "ffae75")
    ridge([(0,115), (94,134), (165,123), (226,127), (286,110), (313,115),
           (370,109), (480,83)], "1e224b", 8)
    for y in range(109, H):
        t = (y-109)/35
        x = round(337 - 61*t + (4+16*t)*math.sin(t*10))
        r = int(1 + 19*t*t)
        box(x-r, y, 2*r+1, 1, "f59580")
        box(x-r+1, y, 2*r-1, 1, "584377")
        if y % 5 < 3:
            box(x, y, 1, 1, "ffd186")
    for x, h in [(6, 59), (19, 37), (42, 27), (61, 24), (185, 29), (204, 17),
                 (221, 35), (241, 25), (367, 46), (384, 27), (450, 65), (474, 94)]:
        pine(x, 140, h, "101932")
    ridge([(0,124), (80,141), (138,135), (218,129), (264,144), (300,152),
           (356,130), (397,122), (480,119)], "0c132b", 7)
    for _ in range(160):
        x, y = rng.randrange(W), rng.randrange(123, H)
        if pixels[y][x] == "0c132b":
            box(x, y, rng.randrange(1, 5), 1, rng.choice(["24405b", "1b2949", "386078"]))
    box(390, 126, 31, 2, "27506a")
    for j, row in enumerate(FIRD.splitlines()):
        for i, key in enumerate(row):
            if key != " ":
                box(376 + 2*i, 57 + 2*j, 2, 2, PALETTE[key])

    label("Harsh Pathak", TITLE, 27, 48, 3, "191634")
    label("Harsh Pathak", TITLE, 27, 45, 3, "fff3d9")
    label("BHILAI / INDIA", SMALL, 29, 85, 1, "8df8d2")

    # Keep each star in place across pushes. The most recent one turns gold.
    stars = []
    for repo_id in sorted(project_ids):
        seed = random.Random(repo_id)
        for _ in range(100):
            x, y = seed.randrange(14, W-13), seed.randrange(8, 35)
            if all((x-u)**2+(y-v)**2 > 20**2 for u, v in stars):
                break
        stars.append((x, y))
        latest = repo_id == project_ids[0]
        r, color = (4, "ffc04f") if latest else (2, "89f9e4")
        box(x-r, y, 2*r+1, 1, color)
        box(x, y-r, 1, 2*r+1, color)
        if latest:
            box(x-1, y-1, 3, 3, "fff2ae")
        box(x, y, 1, 1, "ffffff")
    for _ in range(130):
        x, y = rng.randrange(W), rng.randrange(40)
        if all((x-u)**2+(y-v)**2 > 60 for u, v in stars):
            box(x, y, 1, 1, rng.choice(["9d86bb", "5a5892", "676399"]))
    return png(pixels)
