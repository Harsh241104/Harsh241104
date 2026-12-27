# Switch the live profile

Open [Switch profile](https://github.com/Harsh241104/Harsh241104/actions/workflows/switch-profile.yml)
and select **Run workflow**. Leave the branch on **main**, choose a design in the
second menu and run it. The run summary links to the outgoing save. The current
design name lives in [active-profile](./active-profile).

| Choice | What appears on the profile |
| --- | --- |
| [rabu-studio](https://github.com/Harsh241104/Harsh241104/tree/rabu-studio) | Fird’s original animations, sketchbook cover and debugging puzzle |
| [fird-universe](https://github.com/Harsh241104/Harsh241104/tree/fird-universe) | Pixel astronaut and project planets |
| [satpura](https://github.com/Harsh241104/Harsh241104/tree/satpura) | The original mountain panorama and star map |
| [TONY-STARK-INSPIRATI](https://github.com/Harsh241104/Harsh241104/tree/TONY-STARK-INSPIRATI) | An unfinished static draft with missing bot artwork. Daily refresh pauses while this is live. |
| **save-only** | Save the current version and keep it live. |
| **undo** | Swap the current profile with the one shown before the last switch. |

## What happens to edits

Edit the live README on `main` outside its generated markers. Before each switch,
the workflow saves the outgoing commit on `saved/<design>` and `saved/previous`.
Both saves and the new profile publish together. The original design branches
stay intact. No force pushes are used.

When you return to a design, its latest save takes priority. To pick up changes
you made on the original design branch, check **Load the original design branch**.
Use **undo** to reverse that switch. Only the README, artwork and matching
`.github/profile` generator are restored. The switcher stays on `main`.

The daily refresh and switching jobs share a queue. Wait for one switch to finish
before starting the next. For an immediate data refresh, run
[Refresh profile](https://github.com/Harsh241104/Harsh241104/actions/workflows/profile.yml)
on `main` after switching.
