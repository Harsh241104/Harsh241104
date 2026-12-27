"""Refresh the profile from GitHub's public repository list with Python 3.11+."""

from collections import Counter
import html
import json
import os
from pathlib import Path
import re
from textwrap import shorten
from urllib.request import Request, urlopen

from sky import render
from stack import AREAS, CONTRIBUTIONS, technologies

ROOT = Path(__file__).resolve().parents[2]
OWNER = "Harsh241104"
START = "<!-- projects:start -->"
END = "<!-- projects:end -->"

# Display names and copy for projects with a story or a demo.
PICKS = {
    "Rabu-companion": (
        "Rabu",
        "Fird, the little tutor in the banner, asks questions to help you find a bug. "
        "[Try a lesson](https://meet-fird.vercel.app/#demo)",
    ),
    "Satpura-Life-Line-Web-Game": (
        "Satpura Lifeline",
        "Drive a convoy through Pench and bring all five crew members home. "
        "[Play on desktop](https://harsh241104.github.io/Satpura-Life-Line-Web-Game/)",
    ),
    "JeevSeva": (
        "JeevSeva",
        "My final-year project connects people reporting injured animals with local rescue volunteers.",
    ),
    "resume-jd-agent-capstone": (
        "Interview prep",
        "Compare a résumé with a job description and get five practice questions based on the gaps.",
    ),
    "Hand-gesture-control": (
        "Gesture mouse",
        "Use a webcam to move the pointer, click and drag with hand gestures.",
    ),
    "git-to-linkden-automation": (
        "Release drafts",
        "Turn GitHub releases into LinkedIn drafts for review in Telegram.",
    ),
    "Virtual-Companion-Rabu": (
        "Virtual Rabu",
        "My first desktop tutor experiments with a 3D avatar, voice greetings and reminders.",
    ),
    "voice-enabled-chess": (
        "Just Chess",
        "Call out a move and see what the browser heard before the computer replies.",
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

    lines = ["| Area | Technologies I use |", "| :--- | :--- |"]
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


def section(repos):
    latest = repos[0]
    heading = PICKS.get(latest["name"], (latest["name"],))[0]
    lines = [
        stack_section(repos),
        "",
        "## Recent projects",
        "",
        f"The sky above tracks **{len(repos)} public {'projects' if len(repos) != 1 else 'project'}**, "
        f"one bright star per project. The gold star belongs to **{plain(heading)}**, the most recently updated.",
        "",
        "| Project | What it does |",
        "| :--- | :--- |",
    ]
    for repo in repos[:5]:
        name = repo["name"]
        fallback = repo["description"] or repo["language"] or "View source"
        label, copy = PICKS.get(name, (name, plain(fallback)))
        lines.append(f"| [{plain(label)}](https://github.com/{OWNER}/{name}) | {copy} |")

    counts = Counter(r["language"] or "Unclassified" for r in repos)
    summary = " · ".join(f"{plain(lang)} × {n}" for lang, n in counts.most_common())
    lines += ["", f"**Primary languages by project** · {summary}"]
    return "\n".join(lines)


def refresh(readme, repos):
    if readme.count(START) != 1 or readme.count(END) != 1 or readme.index(START) >= readme.index(END):
        raise ValueError("Expected exactly one ordered pair of project markers")
    before, after = readme.split(START)[0], readme.split(END)[1]
    return f"{before}{START}\n\n{section(repos)}\n\n{END}{after}"


if __name__ == "__main__":
    repos = projects()
    path = ROOT / "README.md"
    updated = refresh(path.read_text(encoding="utf-8"), repos)
    image = render([r["id"] for r in repos])
    banner = ROOT / "assets" / "satpura.png"
    banner.parent.mkdir(exist_ok=True)
    banner.write_bytes(image)
    path.write_text(updated, encoding="utf-8", newline="\n")
    print(f"Rendered {len(repos)} projects. Latest push in {repos[0]['name']}.")
