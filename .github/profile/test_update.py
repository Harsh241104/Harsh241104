import unittest

from sky import render
from update import END, OWNER, START, projects, refresh, section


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
        self.assertEqual(section(rows).count("](https://github.com/"), 5)
        self.assertIn("Python × 101", section(rows))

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
