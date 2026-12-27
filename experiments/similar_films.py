"""Do films known to be similar have similar paths? Rule and film list: docs/plan.md, steps 3 to 5.

Run: .venv/bin/python experiments/similar_films.py"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import trajectory
from report import report

CONTROL = ("Star Wars: Episode IV - A New Hope_1977", "Star Wars_1977")
SIMILAR = [("Star Wars: Episode IV - A New Hope_1977", "Star Wars: Episode VII - The Force Awakens_2015"),
           ("Dances with Wolves_1990", "Avatar_2009"), ("Die Hard_1988", "Speed_1994"), ("Goodfellas_1990", "Casino_1995"),
           ("Sleepless in Seattle_1993", "You've Got Mail_1998"), ("Pulp Fiction_1994", "Jackie Brown_1997")]
SEQUELS = [("The Godfather_1972", "The Godfather Part II_1974"), ("The Terminator_1984", "Terminator 2: Judgment Day_1991"),
           ("Alien_1979", "Aliens_1986"), ("Toy Story_1995", "Toy Story 3_2010")]
OPTIONS = dict(chunks="words", chunk_words=200, smooth=2.0, show_masking=False, synthetic_vectors=False)

if __name__ == "__main__":
    names = list(dict.fromkeys(n for p in SIMILAR + SEQUELS + [CONTROL] for n in p))
    _, pairs = trajectory.build(names, argparse.Namespace(**OPTIONS, out="similar_films"))
    report(names, pairs, {"Similar": SIMILAR, "Sequels": SEQUELS}, CONTROL)
