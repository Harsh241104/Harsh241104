from base64 import b64decode
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import xml.etree.ElementTree as ET

from cover import ASSETS, CLIPS, TOTAL, cover
from sky import globe, render
from stack import STACKS, technologies
from update import END, OWNER, PICKS, ROOT, START, achievements, draw, projects, refresh, section


def repo(number, **changes):
    return dict({
        "id": number, "name": f"project-{number}", "owner": {"login": OWNER},
        "private": False, "visibility": "public", "fork": False, "disabled": False,
        "archived": False, "language": "Python", "description": None,
        "pushed_at": "2026-10-05T04:03:02Z",
    }, **changes)


class ProfileTests(unittest.TestCase):
    def test_only_original_public_projects(self):
        rows = [
            repo(1), repo(2, private=True), repo(3, fork=True), repo(4, disabled=True),
            repo(5, archived=True), repo(6, visibility="internal"), repo(7, name=OWNER.lower()),
            repo(8, owner={"login": "other"}), repo(9, pushed_at=None),
        ]
        self.assertEqual(projects(lambda _: rows), [repo(1)])

    def test_pagination_and_sorting(self):
        newest = repo(101, pushed_at="2026-10-05T05:00:00Z")
        pages = {1: [repo(n) for n in range(100)], 2: [repo(99), newest]}
        rows = projects(pages.get)
        self.assertEqual(len(rows), 101)
        self.assertEqual(rows[0], newest)
        stacks, recent = section(rows).split("## Projects")
        inner, outer = recent.split("Explore the outer planets")
        self.assertEqual(inner.count("assets/planets/"), 8)
        self.assertEqual(outer.count("assets/planets/"), 93)
        self.assertEqual(stacks.split("## Tech stack")[1].count("](https://github.com/Harsh241104/project-"), 101)
        self.assertIn("Python × 101", section(rows))

    def test_all_curated_projects_have_a_stack(self):
        self.assertEqual(set(PICKS), set(STACKS))
        rows = [repo(i, name=name, language=None) for i, name in enumerate(PICKS)]
        output = section(rows)
        for name, tools in STACKS.items():
            self.assertIn(f"/{name}) | " + " · ".join(tools), output)
        self.assertIn("Projects I contributed to", output)
        self.assertEqual(output.count("assets/stack/"), 7)

    def test_new_projects_use_language_and_recognized_topics(self):
        entry = repo(12, language="Rust", topics=["react", "nodejs", "anything-else"])
        self.assertEqual(technologies(entry), ["Rust", "React", "Node.js"])
        self.assertIn("Rust · React · Node.js", section([entry]))

    def test_profile_keeps_bio_and_hides_push_dates(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        result = refresh(readme, [repo(1)])
        self.assertLess(result.index("## About me"), result.index("## Tech stack"))
        self.assertLess(result.index("## Tech stack"), result.index("## Projects"))
        self.assertEqual(readme.split(START)[0], result.split(START)[0])
        self.assertIn("| Project | What you can do |\n| :--- | :--- |", result)
        self.assertEqual(readme.split(END)[1], result.split(END)[1])
        self.assertIn("## Ask Fird", result)
        self.assertIn("The latest public update was to [**project-1**]", result)
        self.assertNotIn("Last push", result)
        self.assertNotIn("05 Oct 2026", result)

    def test_bad_input_does_not_replace_the_profile(self):
        for response in ([], {"message": "rate limit"}):
            with self.assertRaises(ValueError):
                projects(lambda _: response)
        for text in ("", START, END + START, START + END + END):
            with self.assertRaises(ValueError):
                refresh(text, [repo(1)])

    def test_unrecognized_project_is_plain_text(self):
        result = section([repo(1, language=None, description="x|y\n[go](url) <img>")])
        self.assertIn(r"x\|y \[go\]\(url\) &lt;img&gt;", result)
        self.assertIn("Unclassified × 1", result)

    def test_handwritten_content_survives_repeated_refresh(self):
        original = "intro" + START + "stale data" + END + "footer"
        updated = refresh(original, [repo(1)])
        self.assertTrue(updated.startswith("intro"))
        self.assertTrue(updated.endswith("footer"))
        self.assertNotIn("stale data", updated)
        self.assertEqual(updated, refresh(updated, [repo(1)]))

    def test_banner_tracks_project_order(self):
        image = render([12, 17, 33]).decode()
        ET.fromstring(image)
        self.assertIn("prefers-reduced-motion", image)
        self.assertLess(image.index(globe(12)), image.index(globe(17)))
        self.assertEqual(render(range(1, 9)), render(range(1, 12)))
        self.assertNotEqual(image, render([17, 12, 33]).decode())

    def test_assets_are_repeatable_and_only_stale_planets_removed(self):
        with TemporaryDirectory() as path:
            base = Path(path)
            def snapshot():
                return {p.name: p.read_bytes() for p in base.rglob("*.svg")}
            draw(base, [repo(1), repo(2)])
            first = snapshot()
            for svg in first.values():
                ET.fromstring(svg)
            draw(base, [repo(1), repo(2)])
            self.assertEqual(first, snapshot())
            (base / "planets" / "custom.svg").touch()
            draw(base, [repo(2)])
            self.assertEqual(set(snapshot()), {"2.svg", "custom.svg", "universe.svg"})
            with self.assertRaises(ValueError):
                draw(base, [repo("../test")])

    def test_cover_uses_the_original_rabu_sheets(self):
        svg = (ASSETS / "studio.svg").read_text(encoding="utf-8")
        self.assertIn("prefers-reduced-motion", svg)
        self.assertEqual(svg.count("transform:translate("), TOTAL)
        images = ET.fromstring(svg).findall(".//{http://www.w3.org/2000/svg}image")
        self.assertEqual(len(images), len(CLIPS))
        sheets = {}
        for name, image in zip(CLIPS, images):
            data = image.attrib["{http://www.w3.org/1999/xlink}href"]
            sheets[name] = b64decode(data.split(",", 1)[1], validate=True)
            self.assertEqual(sheets[name][8:12], b"WEBP")
        self.assertEqual(cover(sheets), svg)
        still = (ASSETS / "studio-still.svg").read_text(encoding="utf-8")
        self.assertEqual(cover(sheets, still=True), still)
        self.assertNotIn("@keyframes", still)
        self.assertEqual(still.count("data:image/webp"), 1)

    def test_animated_replies(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        for action in ("Point", "Thinking", "Success", "Hello"):
            path = f"assets/rabu/{action}.webp"
            self.assertIn(path, readme)
            self.assertIn(b"ANIM", (ROOT / path).read_bytes())

    def test_achievements_follow_public_project_data(self):
        entries = [repo(i, language=None) for i in range(1, 11)]
        self.assertIn("0 of 4 unlocked", achievements(entries[:4]))
        self.assertIn("2 of 4 unlocked", achievements(entries))
        entries += [repo(11, name="voice-enabled-chess", language="JavaScript"),
                    repo(12, name="Hand-gesture-control"), repo(13, language="HTML")]
        self.assertIn("4 of 4 unlocked", achievements(entries))


if __name__ == "__main__":
    unittest.main()
