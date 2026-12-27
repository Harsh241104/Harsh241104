# Harsh’s sketchbook

The [cover](../../assets/studio.svg) plays four original animation sheets from
[Rabu’s desktop app](https://github.com/Harsh241104/Rabu-companion/tree/427cd359ad580b8d7cea1d83c3cc24caf954db53/src/rabu/desktop/golden).
The 114 frames play at 12 fps in a 9.5-second loop. A 176-pixel viewport moves
across the six columns of each sheet. CSS switches the little drawings beside
Fird and chooses a light or dark paper color. The cover displays a single waving
pose when reduced motion is requested.

The four replies in **Ask Fird** use Rabu's original animated WebP files from
[docs/fird-soft](https://github.com/Harsh241104/Rabu-companion/tree/427cd359ad580b8d7cea1d83c3cc24caf954db53/docs/fird-soft).
The replies are predefined. GitHub handles the reveal through native details
elements, without scripts or a chatbot service.

Edit [sketchbook.svg](sketchbook.svg) for cover changes. Run
`python -B .github/profile/cover.py` to rebuild it and download the reply clips
from the pinned Rabu revision. The daily refresh leaves these assets untouched.

## Daily updates

[Refresh profile](https://github.com/Harsh241104/Harsh241104/actions/workflows/profile.yml)
runs daily on the default branch at 02:17 UTC (07:47 in India). A manual run on a
preview branch checks the artwork and README. Only a run on main can commit updates.

- [update.py](update.py) reads public GitHub repositories, skipping forks, the profile
  itself, archived projects and disabled repositories. The map follows the most
  recent push to each repository across all branches. Dates stay off the page.
- [sky.py](sky.py) draws each planet from its repository ID. Its look stays the
  same as it moves along the orbit. The first eight planets appear in the bonus scene.
  Additional projects appear under "Explore the outer planets".
- [orbit.svg](orbit.svg) supplies the scene. Fird, the star field, lettering and
  planets are generated locally. Motion is enabled only when the viewer has no
  reduced-motion preference.
- [stack.py](stack.py) combines verified project tools with GitHub primary languages
  and recognized repository topics. Selected contributions to forks appear
  separately. Achievement counts use the current original projects only.
- The workflow stages only the generated artwork and the root README. It skips
  the commit when the generated output is unchanged.

## Customize the profile

Edit the introduction and puzzle outside the project markers in the root README.
New repositories use their GitHub description and primary language automatically.
For custom copy, add the name and description to `PICKS` in [update.py](update.py)
and the verified tools to `STACKS` in [stack.py](stack.py). Keep curated dependencies
up to date by hand. The workflow reads metadata and never runs project code.

## Preview locally

From the repository root, use Python 3.11 or newer. No packages or tokens are required.

```sh
python -B -m unittest discover -s .github/profile
python -B .github/profile/update.py
```
