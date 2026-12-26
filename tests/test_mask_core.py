from types import SimpleNamespace as S

import numpy as np

from story import core, mask

G = [["Vincent Vega", "Vincent", "Vega"], ["The Wolf", "Wolf"]]


def test_mask_forms_and_boundaries():
    assert mask.mask("VINCENT: I'm Vincent Vega. Vega's car.", G) == "CHAR_1: I'm CHAR_1. CHAR_1's car."
    assert mask.mask("The Wolf saw a wolf in Vegas", G) == "CHAR_2 saw a wolf in Vegas"
    assert mask.mask("INT. VINCENT'S HOUSE", G) == "INT. CHAR_1'S HOUSE"
    assert mask.mask("nothing", []) == "nothing"


def test_clean_drops_invented_and_duplicate_names():
    got = mask.clean([["Bob"], ["Mia", "Zelda"], ["Jules", "Mia"]], "Mia met Jules. Jules left. Jules slept.")
    assert got == [["Jules"], ["Mia"]]
    assert mask.clean([["Mia's", "Mia"]], "Mia's car") == [["Mia"]]  # the possessive stays in the text


def test_chunks_are_equal_and_lose_nothing():
    segs = [S(text="a b c d e", heading="ONE"), S(text="f g h i j k", heading="TWO")]
    got = core.chunk(segs, 4)
    assert [c.text for c in got] == ["a b c d", "e f g h", "i j k"]
    assert [c.heading for c in got] == ["ONE", "TWO (+1 more)", "TWO"]
    assert got[0].pct < got[1].pct < got[2].pct < 100
    assert [c.text for c in core.chunk(segs, 10)] == ["a b c d e f g h i j k"]  # short tail joins
    assert core.chunk([], 4) == []


def test_smoothing_commutes_with_projection():
    """The page smooths 3D coordinates; that must equal smoothing the vectors and then projecting."""
    x = core.center(np.random.default_rng(1).normal(size=(40, 16)))
    vt = np.linalg.svd(x - x.mean(0), full_matrices=False)[2][:3]
    vt = vt * np.sign(vt[np.arange(3), np.abs(vt).argmax(1)])[:, None]
    np.testing.assert_allclose(core.smooth(core.pca(x)[0], 2), (core.smooth(x, 2) - x.mean(0)) @ vt.T, atol=1e-9)


def test_order_test_tells_noise_from_a_path():
    rng = np.random.default_rng(3)
    noise = core.center(rng.normal(size=(100, 32)))
    walk = core.center(rng.normal(size=(100, 32)).cumsum(0))
    assert "no different" in core.order_test(noise, 2, n=300)["text"]
    assert "on both checks" in core.order_test(walk, 2, n=300)["text"]
