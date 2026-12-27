"""Package Rabu's original 6-column WebP sheets into a standalone SVG."""

from base64 import b64encode
from pathlib import Path
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parents[1] / "assets"
REVISION = "427cd359ad580b8d7cea1d83c3cc24caf954db53"
SOURCE = f"https://raw.githubusercontent.com/Harsh241104/Rabu-companion/{REVISION}"
CLIPS = {"Hello": 24, "Curious": 24, "Thinking": 36, "Excited": 30}
TOTAL = sum(CLIPS.values())
SIZE = 176
FPS = 12


def fetch(path):
    with urlopen(f"{SOURCE}/{path}.webp", timeout=30) as response:
        data = response.read()
    if data[:4] != b"RIFF" or data[8:12] != b"WEBP":
        raise ValueError(f"Expected WebP for {path}")
    return data


def cover(sheets, *, still=False):
    """Move a 176px viewport between frames at the app's native frame rate."""
    frames, styles, images = [], [], []
    offset = 0
    for name, count in CLIPS.items():
        start = 100 * offset / TOTAL
        end = 100 * (offset + count) / TOTAL
        styles.append(f"#note{name} {{ animation: show{name} {TOTAL/FPS}s step-end infinite }}")
        stops = "" if not offset else "0% { opacity:0 } "
        stops += f"{start:.5f}% {{ opacity:1 }} {end:.5f}% {{ opacity:0 }}"
        styles.append(f"@keyframes show{name} {{ {stops} }}")
        encoded = b64encode(sheets[name]).decode("ascii")
        height = SIZE * (count // 6)
        images.append(f'<image y="{SIZE * (offset//6)}" width="{SIZE*6}" height="{height}" '
                      f'xlink:href="data:image/webp;base64,{encoded}"/>')
        for i in range(offset, offset+count):
            x, y = -(i % 6) * SIZE, -(i // 6) * SIZE
            frames.append(f"{100*i/TOTAL:.5f}% {{ transform:translate({x}px,{y}px) }}")
        offset += count

    css = ["@media (prefers-reduced-motion: no-preference) {", *styles,
           f"#frames {{ animation: flip {TOTAL/FPS}s step-end infinite }}",
           "@keyframes flip {", *frames, "}", "}"]
    # Without animation, show the waving pose from frame 8.
    sprite = ['<svg x="704" y="18" width="265" height="265" viewBox="0 0 176 176" overflow="hidden">',
              '<g id="frames" transform="translate(-352 -176)">', *images, '</g></svg>']
    scene = (HERE / "sketchbook.svg").read_text(encoding="utf-8")
    if still:
        css = []
        sprite = [*sprite[:2], images[0], sprite[-1]]
    return scene.replace("    /* motion */", "\n".join(css)).replace("<!-- sprite -->", "\n".join(sprite))


if __name__ == "__main__":
    sheets = {name: fetch(f"src/rabu/desktop/golden/{name}-176") for name in CLIPS}
    (ASSETS / "studio.svg").write_text(cover(sheets), encoding="utf-8", newline="\n")
    (ASSETS / "studio-still.svg").write_text(cover(sheets, still=True), encoding="utf-8", newline="\n")
    destination = ASSETS / "rabu"
    destination.mkdir(exist_ok=True)
    for action in ("Point", "Thinking", "Success", "Hello"):
        (destination / f"{action}.webp").write_bytes(fetch(f"docs/fird-soft/{action}"))
