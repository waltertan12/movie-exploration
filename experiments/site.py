"""Build the public website from the pages in out/: one shared copy of Plotly, script excerpts cut short, and an index.

Run: .venv/bin/python experiments/site.py. Then deploy with the commands in docs/pages.md."""
import json
import re
import shutil
from pathlib import Path

from plotly.offline import get_plotlyjs

ROOT = Path(__file__).resolve().parents[1]
LETTERS = 60  # the scripts are under copyright, so the public pages quote only an opening line
PAGES = [("story_paths", "Story paths", "Compare any two of 111 stories scene by scene, and see where they match."),
         ("film_map", "Film map", "The same stories grouped by content, by plain words or by the order of events."),
         ("average_story", "The average story", "The faint common order that films share, and how closely each film follows it.")]
# The two older pages also exist as private pages without a site around them, so they get the shared look and links here.
LOOK = """<style>main { max-width: 1160px; padding: 16px 20px 64px; } body { font-size: 16px; } h1 { font-size: 2rem; line-height: 1.15; } h2 { font-size: 1.3rem; line-height: 1.25; }
nav { display: flex; flex-wrap: wrap; gap: 4px 20px; font-size: .9rem; margin-bottom: 28px; } nav a { color: inherit; text-decoration-color: var(--fg2); text-underline-offset: 3px; }
nav [aria-current] { font-weight: 600; text-decoration: none; }</style>
</head>"""


def short(text):
    return text if len(text) <= LETTERS else text[:LETTERS].rsplit(" ", 1)[0] + "…"


def public(name, html):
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
    if "<nav>" in html:
        return html
    links = "".join(f'<a href="{n}.html"{" aria-current=page" if n == name else ""}>{t}</a>' for n, t, _ in PAGES)
    return html.replace("</head>", LOOK, 1).replace("<main>", f'<main>\n<nav><a href="./">Movie story paths</a>{links}</nav>', 1)


if __name__ == "__main__":
    site = ROOT / "out" / "site"
    shutil.rmtree(site, ignore_errors=True)
    site.mkdir(parents=True)
    (site / ".nojekyll").touch()
    (site / "plotly.min.js").write_text(get_plotlyjs())
    for name, _, _ in PAGES:
        (site / f"{name}.html").write_text(public(name, (ROOT / "out" / f"{name}.html").read_text()))
    items = "\n".join(f'<li><a href="{n}.html">{t}</a><br>{d}</li>' for n, t, d in PAGES)
    (site / "index.html").write_text((ROOT / "experiments" / "site.template.html").read_text().replace("<!--PAGES-->", items))
    for f in sorted(site.iterdir()):
        print(f"{f.stat().st_size / 1e6:6.1f} MB  {f.name}")
