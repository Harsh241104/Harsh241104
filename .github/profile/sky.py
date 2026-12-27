"""Draw Fird and the repository planets as standalone, motion-aware SVGs."""

import math
import random
from collections import defaultdict
from pathlib import Path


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
     dmmadddaaaaaaadddamd
     dmmadwdaaaaaaadwdamd
     dmmaAddaaaaaaaAddamd
     dmmaaaaaaaaaaaaaaamd
      dmpppaaadaadaaappmd
      dmaaaaaaaddaaaaaamd
      dbmaaaaaaaaaaaaambd
      dbmaaawwwwwwaaambdmd
      dbmawwwwwwwwwambdmmmd
      dbmwwwwwwwwwwlmbdmgsgd
      ddbllwwwwwwllmbddgwwld
       ddbmlllllllmbd  dwwld
        ddbbmmmmmbbd    ddd
         dddddddddd
        dwwwwwwwwwwld
        dlwwbbbbbwllld
        dlllbgggblllld
        ddddbbbbdddddd
       dbbbbd   dbbbbd
      dwwwwld   dwwwwld
      dllllld   dllllld
       ddddd     ddddd
""".strip("\n")
GLOVE = """
  dddd
 dwwwwd
dwwwwwd d
dwwwwwdwd
dlwwwwwld
 dllwlld
  dggggd
  dyyysd
   dllwwd
    dllwwdd
     dllwwwd
       dddd
""".strip("\n")
PALETTE = dict(d="10162f", b="16435a", t="216179", m="26ae9c", a="67ebc4",
               A="28506a", p="ff8784", g="ec952f", y="ffcf49", s="c87337",
               w="fff5db", l="b6cfce")


# Five tones from night side to sunlit rim. Each original world keeps its color.
WORLDS = [
    "183555 106b77 2abca4 84f7ca e7ffcc",
    "3a2656 9e456a ef746c ffb381 ffe9a3",
    "322659 643aa5 9a71eb d6a6ff ffdaff",
    "182763 2955b6 388ef4 6ad7ff d8fffb",
    "482557 904589 e666b1 ffafcb fff0ca",
    "4b2a43 b9582a ef932e ffda68 fff4be",
    "23305c 5068ab 849fe0 c0deff f1ffff",
    "18334b 246c64 80b849 c4eb60 fffdb6",
]
HOME = {1476984172: 0, 1513242274: 1, 1507453921: 2, 1501501331: 3,
        1482725174: 4, 1497664069: 5, 1422255405: 6, 1407599691: 7}


def svg(title, w, h, content, scale=3):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
            f'width="{w*scale}" height="{h*scale}">\n<title>{title}</title>\n'
            f'{content}\n</svg>\n').encode()


def pixels(grid):
    """Batch adjacent sprite pixels into short horizontal runs of each color."""
    paths = defaultdict(list)
    for (x, y), color in sorted(grid.items()):
        if grid.get((x-1, y)) == color:
            continue
        length = 1
        while grid.get((x+length, y)) == color:
            length += 1
        paths[color].append(f"M{x} {y}h{length}v1h-{length}z")
    return "\n".join(f'<path fill="#{color}" d="{"".join(path)}"/>' for color, path in paths.items())


def letters(text, glyphs, x, y, size, color):
    grid = {}
    cursor = 0
    for letter in text:
        rows = glyphs[letter]
        width = max(rows).bit_length() or 3
        for j, bits in enumerate(rows):
            for i in range(width):
                if bits & (1 << (width - i - 1)):
                    grid[cursor+i, j] = color
        cursor += width + (1 if size == 3 else 2)
    return f'<g transform="translate({x} {y}) scale({size})">{pixels(grid)}</g>'


def globe(repo_id):
    rng = random.Random(repo_id)
    style = HOME.get(repo_id, repo_id % len(WORLDS))
    tones = WORLDS[style].split()
    radius = [9, 8, 8, 9, 7, 9, 8, 8][style]
    grid = {}
    ringed = style in (2, 4, 7)
    slope = rng.choice([-.38, .32, -.23])
    for y in range(-radius, radius+1):
        for x in range(-radius, radius+1):
            depth = radius**2 - x*x - y*y
            if depth < 0:
                continue
            z = math.sqrt(depth)
            band = round(y - slope*x + z*.4)
            noise = math.sin(.6*x+repo_id) + math.cos(y*.9) + math.sin(z*2)
            if style in (0, 1, 3, 6):
                texture = int(noise > .6) - int(noise < -.9)
            else:
                texture = int(band % 7 in (0, 1)) - int(band % 7 == 3)
            light = int((z - x*.85 - y*.8) / radius * 2.2)
            tone = min(4, max(0, light + texture))
            if depth < radius*2 and x+y < -2:
                tone = 4
            grid[x, y] = tones[tone]
    if ringed:
        for x in range(-14, 15):
            offset = 4 * math.sqrt(1 - (x/14)**2)
            grid.setdefault((x, round(slope*x-offset)), tones[2])
            y = round(slope*x+offset)
            grid[x, y] = tones[4]
            grid[x, y+1] = tones[2]
    return pixels(grid)


def planet(repo_id):
    return svg("Project planet", 32, 24,
               f'<g transform="translate(16 12)" shape-rendering="crispEdges">{globe(repo_id)}</g>')


MOTION = """
<style>
@media (prefers-reduced-motion: no-preference) {
  .float { animation: hover 5s ease-in-out infinite }
  .wave { transform-origin: 7px 28px; animation: hello 6s ease-in-out infinite }
  .eyes { transform-origin: 15px 19px; animation: blink 5s infinite }
  .glint { animation: pulse 3.8s ease-in-out infinite alternate }
  .comet { animation: shoot 10s linear infinite }
  .marker { animation: point 2.4s ease-in-out infinite }
}
@keyframes hover { 50% { transform: translateY(-2px) } }
@keyframes hello {
  0%, 10%, 38%, 100% { transform: rotate(0deg) }
  16%, 28% { transform: rotate(22deg) }
  22%, 34% { transform: rotate(-14deg) }
}
@keyframes blink { 0%, 60%, 64%, 100% { transform: scaleY(1) } 62% { transform: scaleY(.1) } }
@keyframes pulse { to { opacity: .25 } }
@keyframes shoot {
  0%, 62% { opacity: 0; transform: translate(0,0) }
  64% { opacity: 1 }
  73%, 100% { opacity: 0; transform: translate(-86px,34px) }
}
@keyframes point { 50% { transform: translateY(-2px) } }
</style>"""


def astronaut():
    parts = defaultdict(dict)
    for y, row in enumerate(FIRD.splitlines()):
        for x, key in enumerate(row):
            if key == " ":
                continue
            part = "body"
            if 17 <= y <= 19 and (9 <= x <= 11 or 19 <= x <= 21):
                part = "eyes"
                parts["body"][x, y] = PALETTE["a"]
            parts[part][x, y] = PALETTE[key]
    for y, row in enumerate(GLOVE.splitlines()):
        for x, key in enumerate(row):
            if key != " ":
                parts["wave"][x-4, y+18] = PALETTE[key]
    return f"""<g class="float">
<circle cx="15" cy="14" r="16.2" fill="#142b53" stroke="#8decff" stroke-width=".7"/>
<path d="M1 12h-2v7h3m27-7h2v7h-3" fill="#fda35b" stroke="#202249"/>
<g shape-rendering="crispEdges">
{pixels(parts["body"])}
<g class="eyes">{pixels(parts["eyes"])}</g>
</g>
<path d="M1 10Q4 1 12 0M23 2l2 1" stroke="#fff8ec" fill="none" stroke-width="1.2"/>
<path d="M27 6Q32 15 26 22" fill="none" stroke="#77b7e7" stroke-width="1.5"/>
<path d="M6 26Q15 33 24 26L23 30Q16 35 7 30Z" fill="#dffff9" stroke="#365885"/>
<path d="M12 30h6v3h-6z" fill="#ef8d47"/><path d="M13 30h4v2h-4z" fill="#ffc85c"/>
<g class="wave" shape-rendering="crispEdges">{pixels(parts["wave"])}</g>
</g>"""


def guide():
    return svg("Fird waving in a space helmet", 42, 48,
               MOTION + f'<g transform="translate(9 6)">{astronaut()}</g>')


def stars():
    rng = random.Random(241104)
    groups = defaultdict(list)
    for _ in range(430):
        x, y = rng.randrange(480), rng.randrange(150)
        if 20 < x < 276 and 19 < y < 81:
            continue
        color = rng.choice(["514883", "345485", "7776b0", "bbcaef"])
        groups[color].append(f"M{x} {y}h1v1h-1z")
    paths = [f'<path fill="#{c}" d="{"".join(d)}"/>' for c, d in groups.items()]
    for i, (x, y) in enumerate([(16, 47), (134, 19), (186, 30), (258, 17),
                                (284, 69), (277, 125), (318, 24), (374, 12),
                                (410, 110), (461, 101), (43, 132), (212, 136)]):
        delay = -i * .5
        color = ["afffff", "ffe7bd", "ab99ff"][i % 3]
        paths.append(f'<path class="glint" style="animation-delay:{delay}s" fill="#{color}" '
                     f'd="M{x} {y}h2v2h2v1h-2v2h-2v-2h-2v-1h2z"/>')
    return "\n".join(paths)


def render(project_ids):
    scene = Path(__file__).with_name("orbit.svg").read_text(encoding="utf-8")
    art = [MOTION, scene.replace("<!-- stars -->", stars()),
           '<g shape-rendering="crispEdges">',
           letters("BHILAI / INDIA", SMALL, 45, 26, 1, "87efdd"),
           letters("Harsh Pathak", TITLE, 27, 48, 3, "784a86"),
           letters("Harsh Pathak", TITLE, 27, 45, 3, "fff2d8")]
    for index, repo_id in enumerate(project_ids[:8]):
        x = 39 + 32*index
        y = round(100 + 11*math.sin(math.pi*index/7))
        art.append(f'<g transform="translate({x} {y})">{globe(repo_id)}</g>')
    art += ['</g>', '<g transform="translate(304 42) scale(2.1)">',
            astronaut(), '</g>']
    return svg("Harsh Pathak | Fird and the project planets", 480, 150, "\n".join(art))
