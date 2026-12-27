# Fird under the Satpura sky

The little tutor is Fird from [Rabu](https://github.com/Harsh241104/Rabu-companion).
The road winds through the hills from [Satpura Lifeline](https://github.com/Harsh241104/Satpura-Life-Line-Web-Game/).

[Refresh profile](https://github.com/Harsh241104/Harsh241104/actions/workflows/profile.yml) runs daily at 02:17 UTC
(07:47 in India). You can also run it from the Actions tab on `main`.

1. [update.py](update.py) reads the public GitHub API and skips forks, archived
   and disabled repositories, and the profile itself.
2. [sky.py](sky.py) uses each repository's numeric ID to position a bright star.
   The latest push across all branches gets the gold star. The smaller dots are scenery.
3. [stack.py](stack.py) combines tools verified in source files and manifests
   with current primary languages and recognized GitHub topics. Selected fork
   contributions are listed separately and excluded from star and language counts.
4. The recent projects table shows the five latest pushes without displaying dates.
   Each original project counts once toward its primary language, regardless of size.
5. The workflow commits the README and PNG only when the output changes.

## Personalize or preview

Edit the introduction and links outside the project markers in the root README.
New projects use their GitHub description automatically. Add a name and a short
description or demo link to `PICKS` in [update.py](update.py) to customize a row.
For a curated project, also add its verified tools to `STACKS` in [stack.py](stack.py).
The daily workflow reads metadata only. Update these lists when dependencies change.

From the repository root, use Python 3.11 or later. No packages or personal tokens are required.

```sh
python -B -m unittest discover -s .github/profile
python -B .github/profile/update.py
```
