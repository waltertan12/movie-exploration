"""Build the public website from the pages in out/: one shared copy of Plotly, script excerpts cut short, and an index.

Run: .venv/bin/python experiments/site.py. Then deploy with the commands in docs/pages.md."""
import json
import re
import shutil
from pathlib import Path

from plotly.offline import get_plotlyjs

ROOT = Path(__file__).resolve().parents[1]
LETTERS = 60  # the scripts are under copyright, so the public pages quote only an opening line
PAGES = [("film_map", "Film map", "111 films grouped by content, by plain words or by trajectory, with word clouds and an optional 3D view."),
         ("average_story", "The average story", "The faint common order that films share, and how closely each film follows it."),
         ("letterboxd", "86 films", "Letterboxd's top films and a first set of sequels and look-alikes. Overlay any two."),
         ("retellings", "Known retellings", "Films next to the play, book or film they retell."),
         ("similar_films", "21 films", "The first set: films people call similar, and sequels."),
         ("star_wars_4_7", "Star Wars IV and VII", "Two films in detail."),
         ("Pulp_Fiction_1994", "Pulp Fiction", "One film in detail.")]


def short(text):
    return text if len(text) <= LETTERS else text[:LETTERS].rsplit(" ", 1)[0] + "…"


def public(html):
    library = get_plotlyjs().replace("\ufffd", "\\ufffd")
    assert html.count(library) == 1, "This page was made with another Plotly version. Make it again."
    html = html.replace(f"<script>{library}</script>", '<script src="plotly.min.js"></script>')
    start = re.search(r'(?:const D = |id="data">)(?=\{)', html).end()
    data, length = json.JSONDecoder().raw_decode(html[start:])
    for film in data.get("movies", []):
        film["snippet"] = [short(t) for t in film["snippet"]]
    for film in data.get("films", []):
        film["text"] = [short(t.removesuffix("…")) for t in film["text"]]
    packed = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c").replace("\ufffd", "\\ufffd")
    html = html[:start] + packed + html[start + length:]
    assert html.count("<main>") == 1
    return html.replace("<main>", '<main>\n<p style="margin: 0 0 8px"><a href="./" style="color: inherit">All pages</a></p>')


if __name__ == "__main__":
    site = ROOT / "out" / "site"
    shutil.rmtree(site, ignore_errors=True)
    site.mkdir(parents=True)
    (site / ".nojekyll").touch()
    (site / "plotly.min.js").write_text(get_plotlyjs())
    for name, _, _ in PAGES:
        (site / f"{name}.html").write_text(public((ROOT / "out" / f"{name}.html").read_text()))
    items = "\n".join(f'<li><a href="{n}.html">{t}</a><br>{d}</li>' for n, t, d in PAGES)
    (site / "index.html").write_text((ROOT / "experiments" / "site.template.html").read_text().replace("<!--PAGES-->", items))
    for f in sorted(site.iterdir()):
        print(f"{f.stat().st_size / 1e6:6.1f} MB  {f.name}")
