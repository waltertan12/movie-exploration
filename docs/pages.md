# Pages to view

**Public site: https://waltertan12.github.io/movie-exploration/**

Rebuild and deploy it with `experiments/deploy.sh`. It takes the pages from `out/`, shares one copy of Plotly between them and cuts each script excerpt
to 60 letters, because the scripts are under copyright. The site is on the `gh-pages` branch, not on `main`.

The public site has three pages: story paths (`experiments/story_page.py`, any two of 111 stories, with presets), film map and average story. It
replaced the five film pages below, which overlap. They stay as the detailed version, with every plot and number.

The links below are the private versions with longer excerpts. Only Walter can open them, signed in to claude.ai. The files are in `out/`, which is
not in git. Each also works offline.

| private page | what it shows | file in `out/` | made by |
|---|---|---|---|
| [Film map](https://claude.ai/artifact/SCMgH3dVURgJCRpNzvnbhj) | 111 films grouped by content, words or trajectory. Optional 3D, word clouds | `film_map.html` | `experiments/clusters.py`, `clusters2.py`, then `cluster_page.py` |
| [The average story](https://claude.ai/artifact/PyVNCVRT42nZJHF172LDYS) | The common order all films share, and how each film follows it | `average_story.html` | `experiments/arc_page.py` |
| [86 films](https://claude.ai/artifact/2oTyeq5Ue9dAyLZBZPz114) | Letterboxd's top films. Every plot and score | `letterboxd.html` | `experiments/letterboxd.py` |
| [Known retellings](https://claude.ai/artifact/KqRA3T5jDYPDq1qFUb8wqt) | Films next to the play, book or film they retell | `retellings.html` | `experiments/retellings.py` |
| [21 films](https://claude.ai/artifact/Hw8VkaGQmSJEcQo6pgjRrs) | The first set: similar films and sequels | `similar_films.html` | `experiments/similar_films.py` |
| [Star Wars IV and VII](https://claude.ai/artifact/DFoCqmq38rdnRp4LhiDJEK) | Two films in detail | `star_wars_4_7.html` | `trajectory.py compare`, with `--chunks words` |
| [Pulp Fiction](https://claude.ai/artifact/7Sqkn6Q7drjx3NsU1iCdM7) | One film in detail | `Pulp_Fiction_1994.html` | `trajectory.py plot`, with `--chunks words` |

The film map and the average story use chunks that follow the scenes. The other five use 200-word windows. How to read the plots: `../README.md`.
