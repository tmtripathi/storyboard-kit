"""Quick checks of the parts that need no browser or voice.  python -m unittest discover tests"""
import json, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "engine")]
import board, kit, page, timing  # noqa: E402


def load(data):
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / "x.json"
        f.write_text(data if isinstance(data, str) else json.dumps(data), encoding="utf-8")
        return board.load(f)


def one(**scene):
    return {"badge": "Invented", "scenes": [scene]}


class Mistakes(unittest.TestCase):
    """Every wrong storyboard must be refused with words that say what to do."""
    CASES = [
        ('{"scenes": [}', "line 1"),
        ({"scenes": []}, "at least one scene"),
        ({"style": "corprate", "scenes": [{"type": "title", "title": "A"}]}, 'Did you mean "corporate"'),
        (one(type="flwo", title="A", steps=["a", "b"]), 'Did you mean "flow"'),
        (one(type="title", titel="A"), 'Did you mean "title"'),
        (one(type="points", title="A", items=["x"] * 9), "fits 1 to 6"),
        (one(type="bars", title="A", labels=["a", "b"], values=[1]), "2 labels but 1 values"),
        (one(type="bars", title="A", labels=["a", "b"], values=["28%", 2]), "plain number"),
        (one(type="bars", title="A", labels=["a", "b"], values=[-1, 2]), "negative"),
        (one(type="bars", title="A", labels=["a", "b"], values=[1, 2], highlight="c"), "not one of the labels"),
        (one(type="table", title="A", columns=["a", "b"], rows=[["1"]]), "needs 2 cells"),
        (one(type="decision", title="A", question="Q", yes={"label": "Y", "items": ["a"]}), '"no" is missing'),
        (one(type="custom", title="A", module="scenes/none.js"), "there is no file"),
        (one(type="title", title="A", narration=[{"voice": "bf_ema", "text": "Hi"}]), 'Did you mean "bf_emma"'),
        (one(type="title", title="A", narration=[{"tone": "angri", "text": "Hi"}]), "unknown"),
        (one(type="title", title="A", narration=[{"voice": "me"}]), '"text" is missing'),
        (one(type="title", title="A", narration=[{"text": "Hi", "audio": "my-voice/none.wav"}]), "no recording"),
        ({"format": "podcast", "scenes": [{"title": "A"}]}, 'needs "narration"'),
    ]

    def test_messages(self):
        for data, expected in self.CASES:
            with self.subTest(expected), self.assertRaises(board.BoardError) as e:
                load(data)
            self.assertIn(expected, str(e.exception))

    def test_unsourced_figures_warn(self):
        _, warnings = load({"scenes": [{"type": "number", "value": 5, "label": "x"}]})
        self.assertTrue(any("Say where they come from" in w for w in warnings))


class Examples(unittest.TestCase):
    def test_all_load(self):
        for f in (ROOT / "storyboards").glob("*.json"):
            with self.subTest(f.name):
                board.load(f)
        for name, data in kit.STARTERS.items():
            with self.subTest(name):
                load(data)

    def test_samples_show_every_type(self):
        shown = {s["type"] for s in board.load(ROOT / "storyboards/samples.json")[0]["scenes"]}
        self.assertEqual(shown | {"custom"}, set(board.TYPES))


class Timing(unittest.TestCase):
    def test_items_follow_the_words(self):
        spoken = [(0, "First, both sides instruct."), (2, "Then the details must match,"), (4, "and only then can the trade settle.")]
        self.assertEqual(timing.place(["Instruct", "Match", "Settle"], spoken, 0, 6), [.15, 2, 4])

    def test_items_never_go_backwards(self):
        at = timing.place(["Zebra", "Match", "Other", "Instruct"], [(0, "We instruct."), (2, "We match.")], 0, 5)
        self.assertEqual(at, sorted(at))

    def test_first_item_does_not_wait(self):
        self.assertLess(timing.place(["Before", "After"], [(0, "Nothing gets lost, and every idea has an owner.")], 0, 4)[0], .5)

    def test_numbers_stay_whole(self):
        self.assertEqual(timing.phrases("It says 10,000 shares, not 1.5. Really?"), ["It says 10,000 shares,", "not 1.5.", "Really?"])

    def test_captions_cover_all_words(self):
        text = "A long sentence that goes on and on, with a second part that is also long, and a third. Then a short one."
        ph, starts, end = timing.estimate(text)
        caps = timing.captions(ph, starts, end, 46)
        self.assertEqual(" ".join(c["text"] for c in caps), text)
        self.assertTrue(all(len(c["text"]) <= 46 and c["end"] > c["start"] for c in caps), caps)

    def test_clock(self):
        self.assertEqual(page.stamp(59.9996), "00:01:00,000")


if __name__ == "__main__":
    unittest.main()
