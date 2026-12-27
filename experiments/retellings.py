"""Films known to tell the same story as another film, play or book. Rule and lists: docs/plan.md, step 7.

Run: .venv/bin/python experiments/get_books.py, then .venv/bin/python experiments/retellings.py
The Time Machine pair was removed after the first run: MovieSum has the 2002 script under both titles."""
import argparse
from pathlib import Path

from similar_films import CONTROL, OPTIONS, SEQUELS, SIMILAR, trajectory
from report import report

HAMLET, ROMEO, SHREW, DARKNESS = ("Hamlet (the play)", "Romeo and Juliet (the play)", "The Taming of the Shrew (the play)", "Heart of Darkness (the book)")
SAME_WORLD = [("Macbeth_2015", "The Tragedy of Macbeth_2021"), (ROMEO, "Romeo + Juliet_1996"), ("Dune_1984", "Dune_2021"), ("King Kong_1933", "King Kong_2005"),
              ("Carrie_1976", "Carrie_2013"), ("Planet of the Apes_1968", "Planet of the Apes_2001")]
NEW_WORLD = [(HAMLET, "The Lion King_1994"), (HAMLET, "The Northman_2022"), ("The Lion King_1994", "The Northman_2022"), ("Romeo + Juliet_1996", "West Side Story_2021"),
             (SHREW, "10 Things I Hate About You_1999"), (DARKNESS, "Apocalypse Now_1979"), ("Rear Window_1954", "Disturbia_2007"),
             ("Double Indemnity_1944", "Body Heat_1981"), ("It's a Wonderful Life_1946", "The Family Man_2000"),
             ("O Brother, Where Art Thou?_2000", "Cold Mountain_2003"), ("The Big Sleep_1946", "The Big Lebowski_1998")]

if __name__ == "__main__":
    names = list(dict.fromkeys(n for p in NEW_WORLD + SAME_WORLD + SIMILAR + SEQUELS + [CONTROL] for n in p))
    books = Path(__file__).resolve().parents[1] / "data" / "books"
    paths = [str(books / f"{n}.txt") if n in (HAMLET, ROMEO, SHREW, DARKNESS) else n for n in names]
    _, pairs = trajectory.build(paths, argparse.Namespace(**OPTIONS, out="retellings"))
    print(len(names), "stories")
    report(names, pairs, {"Retold in the same world": SAME_WORLD, "Retold in a new world": NEW_WORLD}, CONTROL, 25)
