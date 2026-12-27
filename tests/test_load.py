import json
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from story import load as L  # noqa: E402
from story.load import Segment, load, parse_moviesum, parse_srt, parse_txt, search, tidy  # noqa: E402


def test_tidy_undoes_tokenisation():
    assert tidy("Denny 's , is n't it ?") == "Denny's, isn't it?"
    assert tidy("gon na go , wan na and got ta") == "gonna go, wanna and gotta"
    assert tidy("`` HIS GIRL FRIDAY '' is a middle - aged man") == '"HIS GIRL FRIDAY" is a middle-aged man'
    assert tidy("-LRB- smiles . -RRB-") == "(smiles.)"
    assert tidy("  a   b  ") == "a b"


SCRIPT = """<script>
<scene><stage_direction>INT. CAFE - DAY</stage_direction>
<scene_description>A  cafe .</scene_description>
<character>JACK (V.O.)</character><dialogue>Hi .</dialogue><parenthetical>( smiles . )</parenthetical><dialogue>Bye , Denny 's.</dialogue>
<character>ANNA</character><dialogue>Hey.</dialogue></scene>
<scene><scene_description>Rain .</scene_description><character>JACK</character><dialogue>Still here.</dialogue></scene>
</script>"""


def test_parse_moviesum_segments_and_speakers():
    segs, speakers = parse_moviesum(SCRIPT)
    head = "INT. CAFE - DAY"
    assert [(s.text, s.heading, s.speaker) for s in segs] == [
        (head, head, None),
        ("A cafe.", head, None),
        ("JACK: Hi. (smiles.) Bye, Denny's.", head, "JACK"),
        ("ANNA: Hey.", head, "ANNA"),
        ("Rain.", head, None),
        ("JACK: Still here.", head, "JACK"),
    ]
    assert speakers == {"JACK": 2, "ANNA": 1}


def test_parse_srt_strips_bom_crlf_and_tags():
    text = "﻿1\r\n00:00:01,000 --> 00:00:02,500\r\n<i>Hello</i>\r\nthere\r\n\r\n" \
           "2\r\n00:01:02,000 --> 00:01:03,000\r\n{\\an8}Bye\r\n"
    segs, speakers = parse_srt(text)
    assert segs == [Segment("Hello there", "00:00:01"), Segment("Bye", "00:01:02")]
    assert speakers == {}


def test_parse_txt_headings_cues_and_prose():
    text = ("INT. KITCHEN - NIGHT\n\nThe room is dark.\nIt hums.\n\n"
            "JOHN (V.O.)\n    Where are you?\n\nEXT. STREET\n\nMARY\nHere.\n")
    segs, speakers = parse_txt(text)
    k = "INT. KITCHEN - NIGHT"
    assert segs == [
        Segment(k, k, None),
        Segment("The room is dark. It hums.", k, None),
        Segment("JOHN: Where are you?", k, "JOHN"),
        Segment("EXT. STREET", "EXT. STREET", None),
        Segment("MARY: Here.", "EXT. STREET", "MARY"),
    ]
    assert speakers == {"JOHN": 1, "MARY": 1}


def test_pulp_fiction_real_row():
    if not os.path.exists(os.path.join(L.DATA_DIR, "train.jsonl")):
        pytest.skip("MovieSum data not present")
    movie = load("Pulp Fiction")
    assert movie.title == "Pulp Fiction_1994"
    assert movie.segments[0] == Segment("INT. COFFEE SHOP - MORNING", "INT. COFFEE SHOP - MORNING", None)
    assert movie.segments[2].text == "YOUNG MAN: No, forget it, it's too risky. I'm through doin' that shit."
    assert movie.segments[3].text == ("YOUNG WOMAN: You always say that, the same thing every time: "
                                      "never again, I'm through, too dangerous.")
    assert movie.speakers["YOUNG MAN"] > 0


@pytest.fixture
def fake_moviesum(tmp_path, monkeypatch):
    rows = [("Alpha Movie_2001", "Hi ."), ("Alpha Movie 2_2005", "Yo ."), ("Beta_1999", "Ok .")]
    with open(tmp_path / "train.jsonl", "w", encoding="utf-8") as f:
        for title, line in rows:
            script = f"<script><scene><scene_description>{line}</scene_description></scene></script>"
            f.write(json.dumps({"movie_name": title, "imdb_id": "x", "script": script, "summary": ""}) + "\n")
    monkeypatch.setattr(L, "DATA_DIR", str(tmp_path))
    return tmp_path


def test_search_and_load_moviesum(fake_moviesum):
    assert search("alpha") == ["Alpha Movie 2_2005", "Alpha Movie_2001"]
    assert load("Beta").title == "Beta_1999"
    assert load("Alpha Movie").title == "Alpha Movie_2001"
    assert load("Beta").segments == [Segment("Ok.", "", None)]


def test_load_errors_list_matches(fake_moviesum):
    with pytest.raises(ValueError, match="Alpha Movie_2001"):
        load("Alpha")
    with pytest.raises(ValueError, match="Beta"):
        load("Bta")


def test_load_local_files(tmp_path):
    srt = tmp_path / "clip.srt"
    srt.write_bytes("﻿1\n00:00:03,000 --> 00:00:04,000\nHi\n".encode("utf-8"))
    assert load(str(srt)).segments == [Segment("Hi", "00:00:03")]
    txt = tmp_path / "scene.txt"
    txt.write_bytes("INT. CAFÉ - DAY\n".encode("cp1252"))
    movie = load(str(txt))
    assert movie.title == "scene"
    assert movie.segments[0].text == "INT. CAFÉ - DAY"


def test_parse_txt_reads_a_printed_play():
    segments, speakers = parse_txt("ACT I\n\nSCENE I. Elsinore. A platform.\n\nBARNARDO.\nWho’s there?\n\nFRANCISCO.\nNay, answer me.\n")
    assert speakers == {"BARNARDO": 1, "FRANCISCO": 1}
    assert segments[-1].text == "FRANCISCO: Nay, answer me." and segments[-1].heading == "SCENE I. Elsinore. A platform."
