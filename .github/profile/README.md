# Fird in orbit

[Refresh profile](https://github.com/Harsh241104/Harsh241104/actions/workflows/profile.yml)
runs daily on the default branch at 02:17 UTC (07:47 in India). A manual run on a
preview branch checks the artwork and README. Only a run on main can commit updates.

## How the map works

- [update.py](update.py) reads public GitHub repositories, skipping forks, the profile
  itself, archived projects and disabled repositories. The map follows the most
  recent push to each repository across all branches. Dates stay off the page.
- [sky.py](sky.py) draws each planet from its repository ID. Its look stays the
  same as it moves along the orbit. The first eight planets appear in the banner.
  Additional projects appear under "Explore the outer planets".
- [orbit.svg](orbit.svg) supplies the scene. Fird, the star field, lettering and
  planets are generated locally. Motion is enabled only when the viewer has no
  reduced-motion preference. The README uses links and expandable answers for
  the launch puzzle, with no scripts or tracking.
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
