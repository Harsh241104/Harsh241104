"""Refresh the profile from GitHub's public repository list with Python 3.11+."""

from collections import Counter
import html
import json
import os
from pathlib import Path
import re
from textwrap import shorten
from urllib.request import Request, urlopen

from sky import planet, render
from stack import AREAS, CONTRIBUTIONS, technologies

ROOT = Path(__file__).resolve().parents[2]
OWNER = "Harsh241104"
START = "<!-- projects:start -->"
END = "<!-- projects:end -->"

# Display names and copy for projects with a story or a demo.
PICKS = {
    "Rabu-companion": (
        "Rabu",
        "Find a bug with a little help from Fird. [Try a lesson](https://meet-fird.vercel.app/#demo)",
    ),
    "Satpura-Life-Line-Web-Game": (
        "Satpura Lifeline",
        "Drive a convoy through Pench and bring all five crew members home. "
        "[Play on desktop](https://harsh241104.github.io/Satpura-Life-Line-Web-Game/)",
    ),
    "JeevSeva": (
        "JeevSeva",
        "Report an injured animal and coordinate a rescue with local volunteers.",
    ),
    "resume-jd-agent-capstone": (
        "Interview prep",
        "Turn gaps between a résumé and a job description into five practice questions.",
    ),
    "Hand-gesture-control": (
        "Gesture mouse",
        "Move the pointer, click and drag with a webcam and hand gestures.",
    ),
    "git-to-linkden-automation": (
        "Release drafts",
        "Turn GitHub releases into LinkedIn drafts for review in Telegram.",
    ),
    "Virtual-Companion-Rabu": (
        "Virtual Rabu",
        "Meet Fird’s predecessor, a 3D desktop companion with voice greetings and reminders.",
    ),
    "voice-enabled-chess": (
        "Just Chess",
        "Say “move knight to F3” and watch the board respond.",
    ),
}


def fetch(page):
    url = f"https://api.github.com/users/{OWNER}/repos?type=owner&per_page=100&page={page}"
    request = Request(url, headers={"User-Agent": "Harsh241104-profile"})
    if token := os.environ.get("GITHUB_TOKEN"):
        request.add_header("Authorization", f"Bearer {token}")
    with urlopen(request, timeout=30) as response:
        return json.load(response)


def projects(get_page=fetch):
    result = {}
    page = 1
    while True:
        repos = get_page(page)
        if not isinstance(repos, list):
            raise ValueError("Expected a GitHub repository list")
        for repo in repos:
            if (repo["private"] or repo["visibility"] != "public" or repo["fork"]
                    or repo["archived"] or repo["disabled"] or not repo["pushed_at"]
                    or repo["owner"]["login"].lower() != OWNER.lower()
                    or repo["name"].lower() == OWNER.lower()):
                continue
            result[repo["id"]] = repo
        if len(repos) < 100:
            break
        page += 1
    if not result:
        raise ValueError("No public projects found. Keeping the current profile.")
    return sorted(result.values(), key=lambda r: (r["pushed_at"], r["id"]), reverse=True)


def plain(value):
    """Keep new project descriptions inside a single Markdown table cell."""
    value = shorten(value, width=140, placeholder="…")
    return re.sub(r"([\\|\[\]()*_`~])", r"\\\1", html.escape(value, quote=False))


def stack_section(repos):
    """Show the main tools first, with a drill-down for every project."""
    used = set()
    rows = []
    for repo in repos:
        name = repo["name"]
        title = PICKS.get(name, (name,))[0]
        tools = technologies(repo)
        used.update(tools)
        stack = " · ".join(map(plain, tools)) or "See repository"
        rows.append(f"| [{plain(title)}](https://github.com/{OWNER}/{name}) | {stack} |")

    contributions = []
    for name, (title, tools) in CONTRIBUTIONS.items():
        used.update(tools)
        contributions.append(f"| [{title}](https://github.com/{OWNER}/{name}) | {' · '.join(tools)} |")

    lines = ["| Inventory | Technologies I use |", "| :--- | :--- |"]
    for icon, area, choices in AREAS:
        tools = [tool for tool in choices if tool in used]
        if icon == "code":
            known = {tool for _, _, group in AREAS for tool in group}
            languages = {repo["language"] for repo in repos if repo["language"]}
            tools += sorted(languages - known)
        if tools:
            tile = f'<img src="./assets/stack/{icon}.svg" width="24" align="middle" alt="">'
            lines.append(f"| {tile} **{area}** | {' · '.join(map(plain, tools))} |")
    lines += [
        "", "<details>", "<summary>See the stack for each project</summary>", "",
        "| My projects | Technologies |", "| :--- | :--- |", *sorted(rows, key=str.lower), "",
        "| Projects I contributed to | Technologies |", "| :--- | :--- |", *contributions,
        "", "</details>",
    ]
    return "\n".join(lines)


def achievements(repos):
    counts = Counter(r["language"] or "Unclassified" for r in repos)
    languages = len(counts.keys() - {"Unclassified"})
    tools = {tool for repo in repos for tool in technologies(repo)}
    goals = [
        (5, len(repos), "Explorer", "Publish five original projects"),
        (3, languages, "Polyglot", "Use three primary languages across projects"),
        (2, len(tools & {"OpenCV", "Web Speech API"}), "Hands free", "Build with vision and voice"),
        (10, len(repos), "Constellation", "Publish ten original projects"),
    ]
    unlocked = sum(value >= target for target, value, _, _ in goals)
    lines = ["<details>", f"<summary>Achievements · {unlocked} of {len(goals)} unlocked</summary>", ""]
    for target, value, name, goal in goals:
        mark = "★" if value >= target else "☆"
        lines.append(f"- {mark} **{name}** · {goal} ({min(value, target)}/{target})")
    totals = " · ".join(f"{plain(lang)} × {n}" for lang, n in counts.most_common())
    return "\n".join([*lines, "", f"**Primary languages by project** · {totals}", "", "</details>"])


def project_link(repo, icon=""):
    name = repo["name"]
    fallback = repo["description"] or repo["language"] or "View source"
    label, copy = PICKS.get(name, (name, plain(fallback)))
    return f"[{icon}**{plain(label)}**](https://github.com/{OWNER}/{name})", copy


def section(repos):
    latest, description = project_link(repos[0])
    lines = [
        "<details>",
        "<summary><strong>What has Harsh been working on lately?</strong></summary>",
        "",
        '<img align="left" width="100" src="./assets/rabu/Hello.webp" alt="Fird waving">',
        "",
        f"The latest public update was to {latest}.",
        "",
        description,
        "",
        '<br clear="all">',
        "</details>",
        "",
        "## Tech stack",
        "",
        stack_section(repos),
        "",
        "## Projects",
        "",
        "<details>",
        "<summary>After hours · Take Fird into orbit</summary>",
        "",
        "![Pixel-art Fird floating beside the project planets](./assets/universe.svg)",
        "",
        "The planets follow the project list from left to right. The gold marker shows the latest update.",
        "",
        "</details>",
        "",
        "| Project | What you can do |",
        "| :--- | :--- |",
    ]
    for i, repo in enumerate(repos):
        if i == 8:
            lines += ["", "<details>", "<summary>Explore the outer planets</summary>", "",
                      "| Project | What you can do |", "| :--- | :--- |"]
        icon = f'<img src="./assets/planets/{repo["id"]}.svg" width="40" align="middle" alt=""> '
        link, copy = project_link(repo, icon)
        lines.append(f"| {link} | {copy} |")
    if len(repos) > 8:
        lines += ["", "</details>"]
    lines += ["", achievements(repos)]
    return "\n".join(lines)


def refresh(readme, repos):
    if readme.count(START) != 1 or readme.count(END) != 1 or readme.index(START) >= readme.index(END):
        raise ValueError("Expected exactly one ordered pair of project markers")
    before, after = readme.split(START)[0], readme.split(END)[1]
    return f"{before}{START}\n\n{section(repos)}\n\n{END}{after}"


def draw(assets, repos):
    ids = [r["id"] for r in repos]
    if not all(type(repo_id) is int and repo_id > 0 for repo_id in ids):
        raise ValueError("Invalid repository ID")
    folder = assets / "planets"
    folder.mkdir(exist_ok=True, parents=True)
    (assets / "universe.svg").write_bytes(render(ids))
    for repo_id in ids:
        (folder / f"{repo_id}.svg").write_bytes(planet(repo_id))
    for old in folder.glob("*.svg"):
        if old.stem.isdecimal() and int(old.stem) not in ids:
            old.unlink()


if __name__ == "__main__":
    repos = projects()
    path = ROOT / "README.md"
    updated = refresh(path.read_text(encoding="utf-8"), repos)
    draw(ROOT / "assets", repos)
    path.write_text(updated, encoding="utf-8", newline="\n")
    print(f"Rendered {len(repos)} projects. Latest push in {repos[0]['name']}.")
