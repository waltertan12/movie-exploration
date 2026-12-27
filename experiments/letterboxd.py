"""Letterboxd's top films added to the first set, and a re-test on new pairs. Rule and lists: docs/plan.md, step 6.

Run: .venv/bin/python experiments/letterboxd.py"""
import argparse
from pathlib import Path

from similar_films import CONTROL, OPTIONS, SEQUELS, SIMILAR, trajectory
from report import report

LOTR = [f"The Lord of the Rings: {t}" for t in ("The Fellowship of the Ring_2001", "The Two Towers_2002", "The Return of the King_2003")]
NEW_SIMILAR = [("Alien_1979", "The Thing_1982"), ("Se7en_1995", "The Silence of the Lambs_1991"), ("Schindler's List_1993", "The Pianist_2002"),
               ("The Shawshank Redemption_1994", "One Flew Over the Cuckoo's Nest_1975"), ("The Shawshank Redemption_1994", "The Green Mile_1999"),
               ("Dead Poets Society_1989", "Good Will Hunting_1997"), ("Double Indemnity_1944", "Chinatown_1974"),
               ("Amadeus_1984", "The Prestige_2006"), ("Barry Lyndon_1975", "There Will Be Blood_2007")]
NEW_SEQUELS = [(LOTR[0], LOTR[1]), (LOTR[1], LOTR[2]), (LOTR[0], LOTR[2]),
               ("Spider-Man: Into the Spider-Verse_2018", "Spider-Man: Across the Spider-Verse_2023"),
               ("Star Wars: Episode IV - A New Hope_1977", "Star Wars: Episode V - The Empire Strikes Back_1980")]

if __name__ == "__main__":
    listed = [line.split("\t")[1] for line in (Path(__file__).with_name("letterboxd.tsv")).read_text().splitlines() if not line.startswith("#")]
    names = list(dict.fromkeys([n for p in SIMILAR + SEQUELS + [CONTROL] for n in p] + listed))
    _, pairs = trajectory.build(names, argparse.Namespace(**OPTIONS, out="letterboxd"))
    print(len(names), "films")
    report(names, pairs, {"NEW similar": NEW_SIMILAR, "NEW sequels": NEW_SEQUELS, "First similar": SIMILAR, "First sequels": SEQUELS}, CONTROL, 25)
