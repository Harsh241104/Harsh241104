"""Save and restore designs on a clean main checkout with all origin refs."""

import os
from pathlib import Path
import subprocess

ACTIVE = Path(".github/active-profile")
LEGACY = "TONY-STARK-INSPIRATI"
DESIGNS = {"satpura", "fird-universe", "rabu-studio", LEGACY}


def git(*args):
    return subprocess.check_output(["git", *args], text=True, encoding="utf-8").strip()


def remote(name):
    return f"refs/remotes/origin/{name}"


def report(message):
    print(message)
    if summary := os.getenv("GITHUB_STEP_SUMMARY"):
        with open(summary, "a", encoding="utf-8") as out:
            print(message, file=out)


def switch(target, original=False):
    if git("branch", "--show-current") != "main" or git("status", "--porcelain"):
        raise SystemExit("Run only on a clean main checkout.")
    before = git("rev-parse", "HEAD")
    if before != git("rev-parse", remote("main")):
        raise SystemExit("Checkout differs from origin/main. Run again on the latest main.")
    current = ACTIVE.read_text().strip()
    if current not in DESIGNS:
        raise SystemExit("Unknown active design.")

    saved = f"saved/{current}"
    save_ref = f"{before}:refs/heads/{saved}"
    link = f"[{saved}](https://github.com/Harsh241104/Harsh241104/tree/{saved})"
    if target == "save-only" or (target == current and not original):
        git("push", "origin", save_ref)
        report(f"Saved **{current}** to {link}. The live profile is unchanged.")
        return

    if target == "undo":
        source = "saved/previous"
        if not git("branch", "-r", "--list", f"origin/{source}"):
            raise SystemExit("No previous profile to restore yet.")
        target = git("show", f"{remote(source)}:{ACTIVE.as_posix()}")
    elif target in DESIGNS:
        resume = f"saved/{target}"
        has_save = git("branch", "-r", "--list", f"origin/{resume}")
        source = resume if has_save and not original else target
    else:
        raise SystemExit("Unknown design.")
    if target not in DESIGNS:
        raise SystemExit("Invalid previous design.")

    # Restore only the display and its generator. Never import another workflow.
    paths = ["README.md", "assets"]
    if current != LEGACY or target != LEGACY:
        paths.append(".github/profile")
    git("restore", "--source", remote(source), "--staged", "--worktree", "--", *paths)
    if not Path("README.md").read_text(encoding="utf-8").strip():
        raise SystemExit("Empty profile. Nothing published.")
    if target != LEGACY and not Path(".github/profile/update.py").is_file():
        raise SystemExit("Missing profile updater. Nothing published.")
    ACTIVE.write_text(target + "\n", encoding="utf-8", newline="\n")
    git("add", "--", ACTIVE.as_posix())
    if not git("diff", "--cached", "--name-only"):
        report("Already displaying this exact design. No changes needed.")
        return
    git("commit", "-m", f"Switch profile from {current} to {target} using {source}")
    # The saved refs only advance along main's history. A rejected ref update
    # must leave the live profile and both save points untouched.
    git("push", "--atomic", "origin", save_ref,
        f"{before}:refs/heads/saved/previous", "HEAD:refs/heads/main")
    report(f"Saved **{current}** to {link}. Now showing **{target}** from `{source}`. "
           "Choose **undo** to restore the previous profile.")


if __name__ == "__main__":
    switch(os.environ["DESIGN"], os.environ.get("ORIGINAL") == "true")
