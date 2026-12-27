"""Load MovieSum scripts, SRT subtitles and plain-text screenplays into one Movie shape."""

import difflib
import json
import os
import re
import xml.etree.ElementTree as ET
from collections import Counter
from dataclasses import dataclass

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(ROOT, "data", "moviesum")
SPLITS = ("train.jsonl", "val.jsonl", "test.jsonl")


@dataclass
class Segment:
    text: str
    heading: str
    speaker: str | None = None


@dataclass
class Movie:
    title: str
    segments: list[Segment]
    speakers: dict[str, int]
    source: str


_LRB = re.compile(r"-LRB-|-RRB-")
_QUOTE_PAIR = re.compile(r"``\s*(.+?)\s*''", re.S)
_CLITIC = re.compile(r"(?<=\w) (n't|'s|'ll|'re|'ve|'d|'m)(?!\w)", re.I)
_GON_NA = re.compile(r"\b(gon na|wan na|got ta)\b", re.I)
_PUNCT = re.compile(r"\s+([,.!?;:])")
_OPEN_BRACKET = re.compile(r"\(\s+")
_CLOSE_BRACKET = re.compile(r"\s+\)")
_HYPHEN = re.compile(r"(?<=[a-z]) - (?=[a-z])")
_HEADING = re.compile(r"^(?:ACT|SCENE) [IVX]+\b|^(?:INT|EXT)(?:/(?:INT|EXT))?\b|^I/E\b|^[IE]\.\s")
_CUE_BRACKET = re.compile(r"\s*\([^()]*\)$")
_CUE_STAR = re.compile(r"\s*\\?\*$")


def tidy(text: str) -> str:
    """Undo Penn Treebank tokenisation conservatively and collapse whitespace."""
    text = _LRB.sub(lambda m: "(" if m.group(0) == "-LRB-" else ")", text)
    text = _QUOTE_PAIR.sub(r'"\1"', text).replace("``", '"').replace("''", '"')
    text = _CLITIC.sub(r"\1", text)
    text = _GON_NA.sub(lambda m: m.group(0).replace(" ", ""), text)
    text = _PUNCT.sub(r"\1", text)
    text = _OPEN_BRACKET.sub("(", text)
    text = _CLOSE_BRACKET.sub(")", text)
    text = _HYPHEN.sub("-", text)
    return " ".join(text.split())


def _speaker(raw: str) -> str:
    """Strip trailing (V.O.)-style brackets and escaped stars from a cue."""
    s = " ".join(raw.split())
    while True:
        t = _CUE_STAR.sub("", _CUE_BRACKET.sub("", s))
        if t == s:
            return s.strip()
        s = t


def _emit(segments: list[Segment], pieces: list[str], cue: str | None, heading: str) -> None:
    """Flush pending dialogue and parenthetical pieces as one segment."""
    if pieces:
        body = " ".join(pieces)
        segments.append(Segment(tidy(f"{cue}: {body}" if cue else body), heading, cue))
        pieces.clear()


def parse_moviesum(xml: str) -> tuple[list[Segment], dict[str, int]]:
    """Turn one MovieSum <script> into segments and speaker cue counts."""
    root = ET.fromstring(xml)
    segments: list[Segment] = []
    speakers: Counter[str] = Counter()
    heading = ""
    for scene in root.iter("scene"):
        cue: str | None = None
        pieces: list[str] = []
        for el in scene:
            text = " ".join((el.text or "").split())
            if el.tag == "character":
                _emit(segments, pieces, cue, heading)
                cue = _speaker(text) or None
                if cue:
                    speakers[cue] += 1
            elif el.tag in ("dialogue", "parenthetical"):
                if text:
                    pieces.append(text)
            elif el.tag == "stage_direction":
                _emit(segments, pieces, cue, heading)
                cue = None
                if tidy(text):
                    heading = tidy(text)
                    segments.append(Segment(heading, heading, None))
            elif el.tag == "scene_description":
                _emit(segments, pieces, cue, heading)
                cue = None
                if tidy(text):
                    segments.append(Segment(tidy(text), heading, None))
        _emit(segments, pieces, cue, heading)
    return segments, dict(speakers.most_common())


def parse_srt(text: str) -> tuple[list[Segment], dict[str, int]]:
    """Parse an SRT subtitle file into one segment per cue, headed by start time."""
    text = text.lstrip("﻿").replace("\r\n", "\n").replace("\r", "\n")
    segments: list[Segment] = []
    for block in re.split(r"\n\s*\n", text.strip()):
        lines = block.split("\n")
        ti = next((i for i, line in enumerate(lines) if "-->" in line), None)
        if ti is None:
            continue
        m = re.match(r"\s*(\d+):(\d{2}):(\d{2})", lines[ti])
        if not m:
            continue
        start = f"{m.group(1).zfill(2)}:{m.group(2)}:{m.group(3)}"
        body = " ".join(lines[ti + 1:])
        body = re.sub(r"<[^>]*>", "", body)
        body = re.sub(r"\{\\[^}]*\}", "", body)
        body = " ".join(body.split())
        if body:
            segments.append(Segment(body, start))
    return segments, {}


def _is_cue(line: str) -> bool:
    return len(line) <= 40 and line == line.upper() and bool(re.search(r"[A-Z]", line))


def parse_txt(text: str) -> tuple[list[Segment], dict[str, int]]:
    """Parse a plain-text screenplay into heading, cue and prose segments."""
    text = text.lstrip("﻿").replace("\r\n", "\n").replace("\r", "\n")
    lines = text.split("\n")
    segments: list[Segment] = []
    speakers: Counter[str] = Counter()
    heading = ""
    cue: str | None = None
    block: list[str] = []

    def flush() -> None:
        nonlocal cue
        if block:
            body = " ".join(" ".join(block).split())
            segments.append(Segment(f"{cue}: {body}" if cue else body, heading, cue))
            block.clear()
        cue = None

    for i, raw in enumerate(lines):
        line = raw.strip()
        if not line:
            flush()
        elif _HEADING.match(line):
            flush()
            heading = line
            segments.append(Segment(line, line, None))
        elif _is_cue(line) and i + 1 < len(lines) and lines[i + 1].strip():
            flush()
            cue = _speaker(line).rstrip(".") or None  # printed plays write "HAMLET."
            if cue:
                speakers[cue] += 1
        else:
            block.append(line)
    flush()
    return segments, dict(speakers.most_common())


def _index_path() -> str:
    return os.path.join(DATA_DIR, "index.json")


def _build_index() -> dict[str, list]:
    """Stream the MovieSum splits once and record title -> [file, byte offset]."""
    index: dict[str, list] = {}
    for fname in SPLITS:
        path = os.path.join(DATA_DIR, fname)
        if not os.path.exists(path):
            continue
        with open(path, "rb") as f:
            offset = 0
            for line in f:
                index[json.loads(line)["movie_name"]] = [fname, offset]
                offset += len(line)
    tmp = _index_path() + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(index, f)
    os.replace(tmp, _index_path())
    return index


def _index() -> dict[str, list]:
    try:
        with open(_index_path(), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return _build_index()


def _read_row(entry: list) -> dict:
    with open(os.path.join(DATA_DIR, entry[0]), "rb") as f:
        f.seek(entry[1])
        return json.loads(f.readline())


def _base(title: str) -> str:
    return re.sub(r"_\d{4}$", "", title)


def _list(names: list[str]) -> str:
    shown = ", ".join(names[:20])
    return shown + (f" (and {len(names) - 20} more)" if len(names) > 20 else "")


def search(term: str) -> list[str]:
    """Return sorted MovieSum titles containing term, case-insensitively."""
    needle = term.lower()
    return sorted(t for t in _index() if needle in t.lower())


def _resolve(name: str, titles: list[str]) -> str:
    if name in titles:
        return name
    lowered = name.lower()
    base = [t for t in titles if _base(t).lower() == lowered]
    if len(base) == 1:
        return base[0]
    if len(base) > 1:
        raise ValueError(f"{name!r} matches several movies: {_list(sorted(base))}")
    sub = [t for t in titles if lowered in t.lower()]
    if len(sub) == 1:
        return sub[0]
    if len(sub) > 1:
        raise ValueError(f"{name!r} matches several movies: {_list(sorted(sub))}")
    close = difflib.get_close_matches(name, sorted({_base(t) for t in titles}), n=5, cutoff=0.5)
    raise ValueError(f"no MovieSum title matches {name!r}; close matches: {_list(close) or 'none'}")


def _load_moviesum(name: str) -> Movie:
    if not name.strip():
        raise ValueError("empty movie name")
    index = _index()
    title = _resolve(name, list(index))
    row = _read_row(index[title])
    if row["movie_name"] != title:
        index = _build_index()
        row = _read_row(index[title])
    segments, speakers = parse_moviesum(row["script"])
    return Movie(title=title, segments=segments, speakers=speakers, source=f"moviesum/{index[title][0]}")


def _read_text(path: str) -> str:
    with open(path, "rb") as f:
        raw = f.read()
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        return raw.decode("cp1252")


def load(name_or_path: str) -> Movie:
    """Load a .srt/.txt file from disk, or a MovieSum movie by title."""
    if name_or_path.lower().endswith((".srt", ".txt")):
        path = os.path.abspath(name_or_path)
        text = _read_text(path)
        if path.lower().endswith(".srt"):
            segments, speakers = parse_srt(text)
        else:
            segments, speakers = parse_txt(text)
        title = os.path.splitext(os.path.basename(path))[0]
        return Movie(title=title, segments=segments, speakers=speakers, source=path)
    return _load_moviesum(name_or_path)
