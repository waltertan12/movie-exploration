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


def test_scene_chunks_join_short_scenes_and_split_long_ones():
    speech = lambda n, h: S(text=" ".join(["w"] * n), heading=h)
    scene = lambda h, *sizes: [S(text=h, heading=h), *(speech(n, h) for n in sizes)]
    segs = scene("A", 9) + scene("B", 9) + scene("C", *[10] * 4) + scene("D", 19)
    got = core.scene_chunk(segs, 20)
    assert " ".join(c.text for c in got) == " ".join(s.text for s in segs)
    assert [c.heading for c in got] == ["A (+1 more)", "C", "C", "D"]
    assert [len(c.text.split()) for c in got] == [20, 21, 20, 20]
    assert got[0].pct < got[1].pct < got[2].pct < got[3].pct < 100
    assert core.scene_chunk([], 20) == []


def test_smoothing_commutes_with_projection():
    """The page smooths 3D coordinates; that must equal smoothing the vectors and then projecting."""
    x = core.center(np.random.default_rng(1).normal(size=(40, 16)))
    vt = np.linalg.svd(x - x.mean(0), full_matrices=False)[2][:3]
    vt = vt * np.sign(vt[np.arange(3), np.abs(vt).argmax(1)])[:, None]
    np.testing.assert_allclose(core.smooth(core.pca([x])[0][0], 2), (core.smooth(x, 2) - x.mean(0)) @ vt.T, atol=1e-9)


def test_order_test_tells_noise_from_a_path():
    rng = np.random.default_rng(3)
    noise = core.center(rng.normal(size=(100, 32)))
    walk = core.center(rng.normal(size=(100, 32)).cumsum(0))
    assert "no different" in core.order_test(noise, core.pca([noise])[0][0], 2, n=300)["text"]
    assert "on both checks" in core.order_test(walk, core.pca([walk])[0][0], 2, n=300)["text"]


def test_shared_pca_weights_movies_equally():
    """Repeating every chunk of one movie makes it longer but must not move the shared axes."""
    rng = np.random.default_rng(4)
    a, b = core.center(rng.normal(size=(30, 12))), core.center(rng.normal(size=(40, 12)))
    (one, _), v1 = core.pca([a, b])
    (_, _), v2 = core.pca([np.repeat(a, 5, axis=0), b])
    np.testing.assert_allclose(v1, v2)
    np.testing.assert_allclose(one, core.pca([np.repeat(a, 5, axis=0), b])[0][0][::5], atol=1e-9)


def test_similarity_finds_the_same_story_at_another_length():
    rng = np.random.default_rng(5)
    walk = rng.normal(size=(150, 32)).cumsum(0)
    pct = lambda n: (np.arange(n) + 0.5) * 100 / n
    full, half = core.center(walk), core.center(walk[::2])
    other = core.center(rng.normal(size=(90, 32)).cumsum(0))
    t = [core.timeline(x, pct(len(x)), 2) for x in (full, half, other)]
    same, diff = core.similarity(t[0], t[1]), core.similarity(t[0], t[2])
    assert same[0] > 0.9 and same[3] < 0.05
    assert diff[0] < same[0] - 0.3


def test_shape_ignores_content_but_not_timing():
    """Turning the whole path to another direction in space keeps its shape and destroys content similarity.

    The paths wander around a fixed centre, as real films do. Two pure random walks would score about 0.8 against each
    other, because steady drift is a shape too, so the score must be read against unrelated films."""
    rng = np.random.default_rng(6)
    wander = lambda: core.center(core.smooth(rng.normal(size=(120, 32)), 3))
    x, turn, pct = wander(), np.linalg.qr(rng.normal(size=(32, 32)))[0], (np.arange(120) + 0.5) / 1.2
    a, b, other = (core.timeline(v, pct, 2) for v in (x, x @ turn, wander()))
    assert core.shape_similarity(a, b)[0] > 0.99 and abs(core.similarity(a, b)[0]) < 0.3
    assert abs(core.shape_similarity(a, other)[0]) < 0.3


def test_snap_recovers_a_stretched_story():
    rng = np.random.default_rng(7)
    x = core.smooth(rng.normal(size=(200, 32)), 3)
    pct = (np.arange(200) + 0.5) / 2
    a = core.timeline(core.center(x), pct, 0)
    b = core.timeline(core.center(x), pct + 8 * np.sin(np.pi * pct / 100), 0)  # same story, middle told up to 8% later
    (score, p), path = core.snap(a, b)
    assert score > 0.9 > core.similarity(a, b)[0] + 0.2 and p < 0.05
    assert path[0] == [0, 0] and path[-1] == [99, 99] and max(abs(i - j) for i, j in path) <= 15
    assert 5 <= np.mean([j - i for i, j in path if 40 <= i <= 60]) <= 10
    (same, _), straight = core.snap(a, a)
    assert abs(same - 1) < 1e-6 and all(i == j for i, j in straight)
