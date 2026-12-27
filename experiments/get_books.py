"""Download the public-domain originals behind some films from Project Gutenberg into data/books/."""
import re
import urllib.request
from pathlib import Path

BOOKS = {"Hamlet (the play)": (1524, "ACT I\n"), "Romeo and Juliet (the play)": (1513, "THE PROLOGUE\n"),
         "The Taming of the Shrew (the play)": (1508, "INDUCTION\n"), "Heart of Darkness (the book)": (219, "I\n")}
OUT = Path(__file__).resolve().parents[1] / "data" / "books"

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for title, (number, opening) in BOOKS.items():
        with urllib.request.urlopen(f"https://www.gutenberg.org/cache/epub/{number}/pg{number}.txt", timeout=60) as r:
            text = r.read().decode("utf-8-sig").replace("\r\n", "\n")
        text = re.search(r"\*\*\* START OF[^\n]*\n(.*?)\*\*\* END OF", text, re.S).group(1)
        starts = [m.start() for m in re.finditer("^" + re.escape(opening), text, re.M)]
        text = text[starts[-1]:]  # the first match can be the table of contents
        (OUT / f"{title}.txt").write_text(text)
        print(f"{title}: {len(text.split())} words, begins {text[:60]!r}")
