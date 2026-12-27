import unittest

from sky import render
from stack import STACKS, technologies
from update import END, OWNER, PICKS, ROOT, START, projects, refresh, section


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
        stacks, recent = section(rows).split("## Recent projects")
        self.assertEqual(recent.count("](https://github.com/"), 5)
        self.assertEqual(stacks.count("](https://github.com/Harsh241104/project-"), 101)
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
        self.assertLess(result.index("## Tech stack"), result.index("## Recent projects"))
        self.assertEqual(readme.split(START)[0], result.split(START)[0])
        self.assertIn("| Project | What it does |\n| :--- | :--- |", result)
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

    def test_banner_tracks_latest_project(self):
        image = render([12, 17, 33])
        self.assertTrue(image.startswith(b"\x89PNG"))
        self.assertEqual(image, render([12, 33, 17]))
        self.assertNotEqual(image, render([17, 12, 33]))


if __name__ == "__main__":
    unittest.main()
